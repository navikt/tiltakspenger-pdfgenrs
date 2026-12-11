#!/usr/bin/env python3
"""Tester alle brevmalene mot en kjørende pdfgenrs.

Kjøres i testrunner-containeren via ./run_tests.sh (se docker-compose.test.yml).
Ved feil skrives responsene til build/test/ for feilsøking.
"""
import ctypes
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

PDFGENRS_URL = os.environ.get("PDFGENRS_URL", "http://pdfgenrs:8080")
REPO = Path(os.environ.get("REPO_DIR", "/repo"))
DATA_DIR = REPO / "testdata" / "tpts"
TEMPLATE_DIR = REPO / "templates" / "tpts"
VARIANT_DIR = REPO / "test" / "data"
FASIT_HJEMMELTEKSTER = REPO / "test" / "fasit" / "hjemmeltekster.json"
FASIT_HJEMLER = REPO / "test" / "fasit" / "hjemler.json"
DEBUG_DIR = REPO / "build" / "test"

A4_PUNKTER = (595.3, 841.9)

# Datasett der filnavnet ikke er likt malnavnet.
# Varianter i test/data/ bruker konvensjonen <mal>--<variant>.json og trenger ikke listes her.
DATASETT_TIL_MAL = {
    "meldekort-korrigert": "meldekort",
    "meldekort-korrigert-en": "meldekort-en",
}

# Alle utgående brev skal ha den felles halen (vedtaksinfo) og den felles signaturen; unntakene står i UTEN_STANDARDKRAV.
UTGÅENDE_MALER = {
    "klageAvvis",
    "klageForvaltningsmelding",
    "klageInnstilling",
    "meldekortvedtak",
    "revurderingInnvilgelse",
    "stansvedtak",
    "vedtakAvslag",
    "vedtakForlengelse",
    "vedtakInnvilgelse",
    "vedtakOpphør",
}
UTGÅENDE_KRAV = ["Du har rett til å klage", "Har du spørsmål?", "Med vennlig hilsen", "Nav Tiltak Oslo", "side 1 av"]

# Innholdskrav per datasett, utover standardkravene for utgående brev.
# "krever" må finnes i teksten, "forbyr" må ikke finnes.
INNHOLDSKRAV = {
    "klageAvvis": {"krever": ["Du har rett til innsyn"]},
    # klageInnstilling er et oversendelsesbrev, ikke et vedtaksbrev, og har med vilje ingen klagerett-hale.
    "klageInnstilling": {"krever": ["Har du spørsmål?", "Med vennlig hilsen", "Nav Tiltak Oslo", "Oversendelsesbrev til Nav Klageinstans", "side 1 av"]},
    # Forvaltningsmeldingen er informasjon om saksbehandlingstid, ikke et vedtak, og har med vilje ingen klagerett-hale.
    "klageForvaltningsmelding": {"krever": ["Informasjon om saksbehandlingstiden vår", "Vi viser til klagen din av 18. februar 2025", "Svartid", "Du må melde fra om endringer", "Skjer det endringer som kan ha betydning for saken din", "Har du spørsmål?", "Med vennlig hilsen", "Nav Tiltak Oslo", "side 1 av"], "forbyr": ["Du har rett til å klage"]},
    "klageForvaltningsmelding--uten-saksbehandler": {"krever": ["Informasjon om saksbehandlingstiden vår", "Du må melde fra om endringer", "Har du spørsmål?", "Med vennlig hilsen", "side 1 av", "ingen saksbehandler tildelt"], "forbyr": ["Du har rett til å klage"]},
    "vedtakInnvilgelse": {
        "krever": [
            "Du har rett til innsyn",
            "Du må sende meldekort",
            "Når får du pengene?",
            "Du må melde om endringer",
            "Fra og med",
            "Til og med",
            "Tiltakspenger",
            "Barnetillegg",
            "Totalt per dag",
            "for fem dager per uke",
            "For ett barn",
            "For to barn",
            "For tre barn",
            "338",
            "408",
            "463",
            "arbeidsmarkedsloven § 13 første ledd",
            "tiltakspengeforskriften §§ 2, 3 og 6",
            "fordi du deltar på Arbeidstrening.",
        ],
        "forbyr": ["Satsene for", "deltar på arbeidsmarkedstiltak", "tiltakene:"],
    },
    "revurderingInnvilgelse": {"krever": ["Vedtaket ditt om tiltakspenger er endret", "for fem dager per uke", "fordi du deltar på Arbeidstrening.", "Totalt per dag", "For ett barn", "For to barn", "For tre barn", "338", "353", "408", "463"], "forbyr": ["Tiltakspengene for 20", "Barnetillegget for", "Du får barnetillegg"]},
    "vedtakForlengelse": {"krever": ["Tiltakspengene dine er forlenget", "Tiltaket ditt er forlenget.", "om tiltakspenger og barnetillegg.", "for fem dager per uke", "fordi du deltar på Arbeidstrening.", "Totalt per dag", "For to barn", "408"], "forbyr": ["Barnetillegg gis for hvert barn", "Tiltakspengene for 20", "Barnetillegget for", "Du får barnetillegg"]},
    # Forlengelse uten barnetillegg: verken barnetilleggsperioder eller sats for barnetillegg.
    "vedtakForlengelse--uten-barnetillegg": {"krever": ["Tiltakspengene dine er forlenget", "om tiltakspenger.", "Totalt per dag", "298"], "forbyr": ["og barnetillegg", "For ett barn", "Du får barnetillegg", "Barnetillegget for", "Barnetillegg gis for hvert barn", "Vurderingen vår"]},
    # Barn som fyller 16 år i forlengelsen: samme tekster som fritekst ved automatisk forlengelse.
    "vedtakForlengelse--ett-barn-fyller-16": {"krever": ["Ett av dine barn fyller 16 år", "for dette barnet", "For to barn", "For ett barn", "408", "353"], "forbyr": ["Du er innvilget barnetillegg til og med"]},
    "vedtakForlengelse--to-barn-fyller-16": {"krever": ["To av dine barn fyller 16 år", "for disse barna", "For tre barn", "For ett barn", "463", "353"], "forbyr": ["Ett av dine barn"]},
    "vedtakForlengelse--eneste-barn-fyller-16": {"krever": ["Du er innvilget barnetillegg til og med 14. mai 2025", "For ett barn", "353", "298"], "forbyr": ["Barnetillegg gis for hvert barn"]},
    # Samme hode som brevene, men innsendte dokumenter viser mottakstidspunktet med etikett og klokkeslett etter Navs skriveregel, og ingen meldekort-ID.
    "meldekort": {"krever": ["Meldekort for tiltakspenger", "side 1 av", "Fødselsnummer:", "Mottatt: 15. oktober 2024 kl. 13.05"], "forbyr": ["Med vennlig hilsen", "13:05", "Meldekort-ID"]},
    "meldekort-korrigert": {"krever": ["Meldekort for tiltakspenger", "Mottatt: 15. oktober 2024 kl. 13.05"], "forbyr": ["Med vennlig hilsen", "Meldekort-ID"]},
    "meldekort-en": {"krever": ["National identity number:", "Case number:", "Received: 15 October 2024 at 13:05"], "forbyr": ["form ID"]},
    "meldekort-korrigert-en": {"krever": ["National identity number:", "Received: 15 October 2024 at 13:05"], "forbyr": ["form ID"]},
    # Meldekort fra den nye utfyllingsflyten: oppsummeringen lister dagene per type og uke, og ubesvarte dager utelates.
    "meldekort-v2": {
        "krever": ["Mottatt: 15. oktober 2024 kl. 13.05", "Meldekort for uke 40 og 41", "Du har 10 tiltaksdager i denne perioden.", "Dager du deltok på tiltaket:", "Dager du var borte fra tiltaket i perioden:", "Dager med lønnet arbeid som en del av tiltaket:", "Uke 41 (07.10.2024 - 13.10.2024)", "Fravær godkjent av Nav", "Jeg bekrefter at jeg har gitt riktige opplysninger."],
        "forbyr": ["Med vennlig hilsen", "Meldekort-ID", "Ikke besvart", "Lørdag"],
    },
    "meldekort-v2-en": {
        "krever": ["Received: 15 October 2024 at 13:05", "Employment status form for weeks 40 and 41", "You have 10 days with employment scheme activities in this period.", "Days you participated in the employment scheme:", "Days with paid work as part of the employment scheme:", "Week 41 (07.10.2024 - 13.10.2024)", "Absence approved by Nav", "I confirm that I have provided correct information."],
        "forbyr": ["form ID", "No report", "Saturday"],
    },
    "soknad": {
        "krever": ["Navn:", "Saksnummer:", "Sendt til Nav: 5. januar 2025 kl. 12.30", "Bor i Norge", "Bor i et annet EØS-land", "Bor utenfor EØS"],
        "forbyr": ["Med vennlig hilsen", "12:30", "barnet oppholder seg"],
    },
    # Søknader fra før søknaden spurte om oppholdssted har bare ja/nei-svaret på om barnet oppholder seg i Norge eller et annet EØS-land.
    "soknad--uten-oppholdssted": {
        "krever": ["Ja, barnet oppholder seg i Norge eller et annet EØS-land", "Nei, barnet oppholder seg ikke i Norge eller et annet EØS-land"],
        "forbyr": ["Bor i Norge", "Bor utenfor EØS"],
    },
    # Søknader Arena eier, har ikke saksnummer: footeren viser bare sidetallet.
    "soknad--uten-saksnummer": {"krever": ["side 1 av"], "forbyr": ["Saksnummer:"]},
    "klageAvvis--uten-saksbehandler": {"krever": ["ingen saksbehandler tildelt"]},
    # Forhåndsvisning før klagebehandlingen er tildelt: samme kravliste som klageInnstilling, pluss plassholderen for saksbehandler.
    "klageInnstilling--uten-saksbehandler": {"krever": ["Har du spørsmål?", "Med vennlig hilsen", "Nav Tiltak Oslo", "Oversendelsesbrev til Nav Klageinstans", "side 1 av", "ingen saksbehandler tildelt"]},
    "vedtakInnvilgelse--tom-beslutter": {"forbyr": ["ingen saksbehandler tildelt", "Satsene for"]},
    "vedtakInnvilgelse--tom-saksbehandler": {"krever": ["ingen saksbehandler tildelt"], "forbyr": ["Satsene for"]},
    # Antall dager og barn kommer som tall fra saksbehandling-api, og pdfgenrs skriver dem som ord.
    "vedtakInnvilgelse--koder": {"krever": ["for fem dager per uke", "For ett barn", "For to barn", "For 16 barn"], "forbyr": ["for null barn", "Satsene for"]},
    "revurderingInnvilgelse--koder-en-dag": {"krever": ["for en dag per uke"]},
    # Tiltaksnavnene kommer fra saksbehandling-api: ett tiltak står i setningen, flere vises som punktliste.
    "vedtakInnvilgelse--flere-tiltak": {"krever": ["fordi du deltar på tiltakene:", "Arbeidstrening", "Arbeidsforberedende trening"], "forbyr": ["deltar på arbeidsmarkedstiltak", "Satsene for"]},
    # Eldre payload uten tiltaksnavn: faller tilbake til «arbeidsmarkedstiltak».
    "revurderingInnvilgelse--uten-tiltak": {"krever": ["fordi du deltar på arbeidsmarkedstiltak."], "forbyr": ["tiltakene:"]},
    # Antallet varierer i perioden: ingen dagtekst, saksbehandler skriver det i tilleggsteksten.
    "vedtakInnvilgelse--koder-ulike-dager": {"forbyr": ["per uke", "Satsene for"]},
    # Uten barn: barnetilleggskolonnen viser 0, og totalen er bare tiltakspengene.
    "vedtakInnvilgelse--uten-barnetillegg": {"krever": ["Barnetillegg", "Totalt per dag", "298", "0"], "forbyr": ["Du får barnetillegg", "Barnetillegget for", "For null barn", "Satsene for"]},
    # Antall barn endres midt i perioden: to beløp innenfor samme periode.
    "vedtakInnvilgelse--barn-endres-i-perioden": {"krever": ["353", "408", "For ett barn", "For to barn"], "forbyr": ["Satsene for"]},
    # Satsene for neste år er ukjente: forbeholdet gjelder bare beløpene etter sisteKjenteSatsår.
    "vedtakInnvilgelse--ukjent-sats": {
        "krever": [
            "368",
            "312",
            "Siden satsene for 2027 ikke er fastsatt, gjelder satsene for 2026.",
            "31. desember 2026",
            "1. januar 2027",
        ],
        "forbyr": [
            "Med satsene for",
            "Tiltakspengene for 2025 er",
            "Vedtaket ditt gjelder også i",
            "blir beløpet justert automatisk",
        ],
    },
    "vedtakInnvilgelse--ukjent-sats-kun-neste-aar": {
        "krever": [
            "Siden satsene for 2027 ikke er fastsatt, gjelder satsene for 2026.",
            "1. januar 2027",
            "31. januar 2027",
            "312",
            "56",
            "368",
            "For ett barn",
        ],
        "forbyr": ["Med satsene for", "blir beløpet justert automatisk", "Tiltakspengene for 2025 er"],
    },
    "vedtakInnvilgelse--ukjent-sats-flere-perioder": {
        "krever": [
            "Fra og med 1. september 2026 til og med 30. september 2026",
            "Fra og med 1. november 2026 til og med 28. februar 2027",
            "0",
            "312",
            "368",
            "424",
            "For ett barn",
            "For to barn",
            "Siden satsene for 2027 ikke er fastsatt, gjelder satsene for 2026.",
        ],
        "forbyr": ["Med satsene for", "blir beløpet justert automatisk", "Tiltakspengene for 2025 er"],
    },
    "revurderingInnvilgelse--ukjent-sats": {
        "krever": [
            "Vedtaket ditt om tiltakspenger er endret",
            "368",
            "Siden satsene for 2027 ikke er fastsatt, gjelder satsene for 2026.",
            "31. desember 2026",
            "1. januar 2027",
        ],
        "forbyr": ["Med satsene for", "Tiltakspengene for 20", "Barnetillegget for"],
    },
    "vedtakForlengelse--ukjent-sats": {
        "krever": [
            "Tiltakspengene dine er forlenget",
            "368",
            "Siden satsene for 2027 ikke er fastsatt, gjelder satsene for 2026.",
            "31. desember 2026",
            "1. januar 2027",
        ],
        "forbyr": ["Med satsene for", "Tiltakspengene for 20", "Barnetillegget for", "Barnetillegg gis for hvert barn"],
    },
    # Samme personinfo og utsendingsdato som de andre vedtakene, uten klokkeslett.
    # Flere meldeperioder står som punktliste i vedtaket, med endringen for korrigerte perioder og nettoutbetalingen til slutt.
    "meldekortvedtak": {"krever": ["Navn:", "Emil Aremark", "Fødselsnummer:", "18. november 2024", "Slik har vi beregnet utbetalingen", "Vi har endret beregningen av tiltakspengene dine", "Fra og med 4. november 2024 til og med 10. november 2024: 1 690 kroner.", "Det er 338 kroner mindre enn før.", "Til sammen får du utbetalt 1 352 kroner nå.", "Slik har vi vurdert saken din", "tiltakspengeforskriften §§ 3, 5, 6, 10 og", "Korrigert meldekort fra og med 11. november 2024", "Før: Syk", "Før endringen var beløpet 846 kroner.", "nav.no/utbetalinger"], "forbyr": ["Iverksatt", "14:36", "Utbetalingsvedtak", "Totalt utbetalt", "kroner for mye"]},
    "meldekortvedtak--automatisk": {"krever": ["Slik er utbetalingen beregnet", "Automatisk korrigering av tiltakspengene dine", "Automatisk behandlet"], "forbyr": ["Slik har vi beregnet utbetalingen", "Automatisk beregning av tiltakspengene dine", "Vi har endret beregningen av tiltakspengene dine", "Med vennlig hilsen", "Nav Tiltak Oslo", "Slik har vi vurdert saken din"]},
    "meldekortvedtak--automatisk-uten-korrigering": {"krever": ["Slik er utbetalingen beregnet", "Automatisk beregning av tiltakspengene dine", "Automatisk behandlet"], "forbyr": ["Slik har vi beregnet utbetalingen", "Automatisk korrigering av tiltakspengene dine", "Vi har beregnet tiltakspengene dine", "Med vennlig hilsen", "Ingrid Bakke"]},
    "meldekortvedtak--en-periode": {"krever": ["Vi har beregnet tiltakspengene dine", "Du får 1 425 kroner i tiltakspenger for perioden", "fordi du deltar på Jobbklubb."], "forbyr": ["Barnetillegg", "Slik har vi vurdert saken din", "Korrigert", "Før:"]},
    "meldekortvedtak--korrigering-reduksjon": {"krever": ["Vi har beregnet tiltakspengene dine på nytt for perioden", "Det er 712 kroner mindre enn før.", "Det betyr at du har fått utbetalt 712 kroner for mye."], "forbyr": ["Til sammen har du", "Slik har vi vurdert saken din"]},
    # Opphør der ingen av grunnene har hjemmeltekst: begrunnelsen står kun i tilleggsteksten.
    "vedtakOpphør--kun-fritekst": {"krever": ["Slik har vi vurdert saken din", "tiltakspengeforskriften § 3"]},
    # Flere avslagsgrunner står som punktliste etter «Grunnene er:»; én grunn står i konklusjonen etter «fordi». Hjemlene samles til slutt.
    "vedtakAvslag": {"krever": ["1. januar 2025 til og med 10. januar 2025.", "Grunnene er:", "Du deltar ikke på arbeidsmarkedstiltak", "Du mottar en annen pengestøtte til livsopphold.", "Dette kommer frem av arbeidsmarkedsloven"], "forbyr": ["fordi"]},
    "vedtakAvslag--en-grunn": {"krever": ["Du får ikke tiltakspenger fra og med", "10. januar 2025 fordi", "Deltaker i arbeidsmarkedstiltak som har rett til å få dekket", "tiltakspengeforskriften § 8 andre ledd."], "forbyr": ["og barnetillegg fra og med", "Grunnen er", "Grunnene er"]},
    # Med INNVILGET_TILTAKSPENGER som eneste grunn har avslaget sin egen første del, og resten av brevet er likt de andre avslagsbrevene.
    # Den nøyaktige teksten sjekkes mot fasiten i hjemmeltekstvarianter(); her sjekkes at første del ikke blandes med den vanlige avslagsteksten.
    "vedtakAvslag--allerede-innvilget": {"krever": ["Dette kommer frem av", "Slik har vi vurdert saken din"], "forbyr": ["Du får ikke", "Grunnene er", "tiltakene du har", "og barnetillegg i henhold"]},
    "vedtakAvslag--allerede-innvilget-flere-tiltak": {"krever": ["Dette kommer frem av"], "forbyr": ["Du får ikke", "Grunnene er", "tiltaket du har"]},
    "vedtakAvslag--allerede-innvilget-uten-tiltak": {"krever": ["Dette kommer frem av"], "forbyr": ["Du får ikke", "tiltaket du har", "tiltakene du har"]},
    "vedtakAvslag--allerede-innvilget-uten-tidligere-innvilgelse": {"krever": ["Dette kommer frem av"], "forbyr": ["Du får ikke", "for perioden fra", "tiltaket du har", "Du vil motta"]},
    # Samme tilfelle med payloaden fra saksbehandling-api, der saksbehandleren forklarer resten i tilleggsteksten.
    "vedtakAvslag--innvilget-tiltakspenger-uten-tidligere-innvilgelse": {"krever": ["Du har allerede fått innvilget tiltakspenger", "1. januar 2025", "10. januar 2025", "avslår derfor søknaden", "Utbetalingene dine følger det som allerede er innvilget.", "Dette kommer frem av", "Slik har vi vurdert saken din"], "forbyr": ["Du får ikke", "Grunnene er", "for perioden fra", "tiltaket du har", "Du vil motta"]},
    # Begrunnelsene vises hver med sin overskrift; journalnotatet er ikke et brev og har verken klagerett-hale eller signatur.
    "journalnotat": {"krever": ["Notat om vedtak om tiltakspenger", "Begrunnelse for vilkårsvurderingen", "Begrunnelse for barnetillegg", "Notatsdato: 20. mai 2025"], "forbyr": ["Med vennlig hilsen", "Du har rett til å klage"]},
    "journalnotat--kun-barnetillegg": {"krever": ["Begrunnelse for barnetillegg"], "forbyr": ["Begrunnelse for vilkårsvurderingen"]},
    "journalnotat--meldekort": {"krever": ["Begrunnelse", "meldt fravær"], "forbyr": ["Begrunnelse for"]},
}
# Datasett der standardkravene for utgående brev ikke gjelder: automatisk behandlede vedtak har ingen signatur, og klageInnstilling og klageForvaltningsmelding har egne kravlister.
UTEN_STANDARDKRAV = {
    "klageForvaltningsmelding",
    "klageForvaltningsmelding--uten-saksbehandler",
    "klageInnstilling",
    "klageInnstilling--uten-saksbehandler",
    "meldekortvedtak--automatisk",
    "meldekortvedtak--automatisk-uten-korrigering",
}


def malnavn(datasettnavn):
    if "--" in datasettnavn:
        return datasettnavn.split("--")[0]
    return DATASETT_TIL_MAL.get(datasettnavn, datasettnavn)


def vent_på_server():
    frist = time.time() + 60
    while time.time() < frist:
        try:
            urllib.request.urlopen(PDFGENRS_URL, timeout=2)
            return
        except urllib.error.HTTPError:
            return  # Serveren svarte; statuskoden er uinteressant.
        except OSError:
            time.sleep(1)
    print(f"FEIL: pdfgenrs på {PDFGENRS_URL} svarte ikke innen fristen.")
    sys.exit(1)


def render(mal, payload):
    req = urllib.request.Request(
        f"{PDFGENRS_URL}/api/v1/genpdf/tpts/{urllib.parse.quote(mal)}",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def lagre_debug(navn, suffix, innhold):
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)
    path = DEBUG_DIR / f"{navn}{suffix}"
    path.write_bytes(innhold)
    return path


def innholdskrav(navn, mal):
    regler = INNHOLDSKRAV.get(navn, {})
    krever = list(regler.get("krever", []))
    forbyr = list(regler.get("forbyr", []))
    if mal in UTGÅENDE_MALER and navn not in UTEN_STANDARDKRAV:
        krever = UTGÅENDE_KRAV + krever
    return krever, forbyr


# URL-aktig tekst i brevene (nav.no/klage, skatteetaten.no/…, osv.).
# Avsluttende tegnsetting fanges bevisst ikke opp av mønsteret.
URL_MØNSTER = re.compile(r"(?:[a-zA-Z0-9-]+\.)+(?:no|com|net|org)(?:/[A-Za-z0-9#/._~-]*[A-Za-z0-9#_~-])?")


def normaliser_url(url):
    return url.removeprefix("https://").removeprefix("http://").removeprefix("www.").rstrip("/")


def lenkeannotasjoner(pdf, side):
    """Returnerer URI-ene til alle lenkeannotasjoner på siden."""
    urier = []
    for i in range(pdfium_c.FPDFPage_GetAnnotCount(side.raw)):
        annot = pdfium_c.FPDFPage_GetAnnot(side.raw, i)
        if not annot:
            continue
        try:
            if pdfium_c.FPDFAnnot_GetSubtype(annot) != pdfium_c.FPDF_ANNOT_LINK:
                continue
            lenke = pdfium_c.FPDFAnnot_GetLink(annot)
            if not lenke:
                continue
            action = pdfium_c.FPDFLink_GetAction(lenke)
            if not action or pdfium_c.FPDFAction_GetType(action) != pdfium_c.PDFACTION_URI:
                continue
            lengde = pdfium_c.FPDFAction_GetURIPath(pdf.raw, action, None, 0)
            buffer = ctypes.create_string_buffer(lengde)
            pdfium_c.FPDFAction_GetURIPath(pdf.raw, action, buffer, lengde)
            urier.append(buffer.raw.rstrip(b"\x00").decode("utf-8", "replace"))
        finally:
            pdfium_c.FPDFPage_CloseAnnot(annot)
    return urier


def sjekk_lenker(navn, sidenr, sidetekst, urier, feil):
    """Alle URL-er i brevteksten skal være klikkbare lenker med gyldig https-URI.

    Generalisert fra to konkrete feil: lenker som ikke var wrappet i navLenke,
    og navLenke uten scheme (URI-annotasjonen «nav.no» åpner ingenting i PDF-visere).
    """
    ok = True
    for uri in urier:
        if not uri.startswith(("https://", "http://")):
            feil.append(f"{navn}: side {sidenr}: lenke-URI «{uri}» mangler https:// og åpner ikke i PDF-visere")
            ok = False
    normaliserte = {normaliser_url(uri) for uri in urier}
    for url in URL_MØNSTER.findall(sidetekst):
        if normaliser_url(url) not in normaliserte:
            feil.append(f"{navn}: side {sidenr}: «{url}» står i teksten uten å være en klikkbar lenke (bruk navLenke)")
            ok = False
    return ok


def sjekk_tekstkollisjoner(navn, sidenr, tekstside, feil, terskel=0.7, maks_rapportert=3):
    """Ingen synlige tegn skal ligge oppå hverandre (f.eks. dato rendret over annen tekst).

    Sammenligner tegnenes bounding-bokser; par som overlapper mer enn `terskel`
    av det minste tegnets areal regnes som kollisjon. Naboglyfer med kerning
    overlapper langt mindre enn dette, og nabotegn hoppes over fordi ligaturer
    (ff, ft, fi, …) rapporteres av pdfium som flere tegn med samme boks.
    """
    tp = tekstside.raw
    tegn = []
    for i in range(pdfium_c.FPDFText_CountChars(tp)):
        c = chr(pdfium_c.FPDFText_GetUnicode(tp, i))
        if c.isspace() or unicodedata.combining(c):
            continue
        v, h, b, t = (ctypes.c_double() for _ in range(4))
        pdfium_c.FPDFText_GetCharBox(tp, i, ctypes.byref(v), ctypes.byref(h), ctypes.byref(b), ctypes.byref(t))
        if h.value - v.value <= 0 or t.value - b.value <= 0:
            continue
        tegn.append((i, c, v.value, b.value, h.value, t.value))

    rutenett = {}
    kollisjoner = []
    for indeks, (i, c, v, b, h, t) in enumerate(tegn):
        celle = (int((v + h) / 2 // 8), int((b + t) / 2 // 8))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in rutenett.get((celle[0] + dx, celle[1] + dy), ()):
                    i2, c2, v2, b2, h2, t2 = tegn[j]
                    if abs(i - i2) <= 2:
                        continue  # ligatur eller kerning mellom nabotegn
                    overlapp_x = min(h, h2) - max(v, v2)
                    overlapp_y = min(t, t2) - max(b, b2)
                    if overlapp_x <= 0 or overlapp_y <= 0:
                        continue
                    minste_areal = min((h - v) * (t - b), (h2 - v2) * (t2 - b2))
                    if overlapp_x * overlapp_y > terskel * minste_areal:
                        kollisjoner.append((c2, c, (v + h) / 2, (b + t) / 2))
        rutenett.setdefault(celle, []).append(indeks)

    for c2, c, x, y in kollisjoner[:maks_rapportert]:
        feil.append(f"{navn}: side {sidenr}: tegnene «{c2}» og «{c}» overlapper ved ({x:.0f}, {y:.0f}) — tekst rendres oppå annen tekst")
    if len(kollisjoner) > maks_rapportert:
        feil.append(f"{navn}: side {sidenr}: … og {len(kollisjoner) - maks_rapportert} kollisjoner til")
    return not kollisjoner


def sjekk_pdf(navn, mal, body, feil):
    pdf = pdfium.PdfDocument(body)
    try:
        if len(pdf) == 0:
            feil.append(f"{navn}: PDF-en har ingen sider")
            return False

        ok = True
        tekst = ""
        for sidenr, side in enumerate(pdf, start=1):
            bredde, høyde = side.get_size()
            if abs(bredde - A4_PUNKTER[0]) > 1 or abs(høyde - A4_PUNKTER[1]) > 1:
                feil.append(f"{navn}: sidestørrelsen {bredde:.0f}x{høyde:.0f}pt er ikke A4")
                return False
            tekstside = side.get_textpage()
            sidetekst = tekstside.get_text_range()
            tekst += sidetekst
            ok &= sjekk_lenker(navn, sidenr, sidetekst, lenkeannotasjoner(pdf, side), feil)
            ok &= sjekk_tekstkollisjoner(navn, sidenr, tekstside, feil)
            tekstside.close()
            side.close()
        krever, forbyr = innholdskrav(navn, mal)
        for streng in krever:
            # Et tabellbeløp skal finnes som et eget tall, ikke bare som del av saksnummeret eller en dato.
            finnes = re.search(rf"(?<!\d){re.escape(streng)}(?!\d)", tekst) is not None if streng.isdecimal() else streng in tekst
            if not finnes:
                feil.append(f"{navn}: mangler teksten «{streng}»")
                ok = False
        for streng in forbyr:
            if streng in tekst:
                feil.append(f"{navn}: skal ikke inneholde teksten «{streng}»")
                ok = False
        # Datoene fra saksbehandling-api kommer som ISO, så en ISO-dato i brevet er et felt som ikke er formatert.
        if (mal in UTGÅENDE_MALER or mal == "journalnotat") and (treff := re.search(r"\d{4}-\d{2}-\d{2}", tekst)):
            feil.append(f"{navn}: inneholder den uformaterte datoen «{treff.group()}»")
            ok = False
        return ok
    finally:
        pdf.close()


def test_datasett(datafil, feil):
    navn = datafil.stem
    payload = datafil.read_bytes()
    json.loads(payload)  # valider testdataene før de sendes
    test_payload(navn, payload, feil)


def pdftekst(body):
    pdf = pdfium.PdfDocument(body)
    try:
        return "".join(side.get_textpage().get_text_range() for side in pdf)
    finally:
        pdf.close()


BUNNTEKST = re.compile(r"(Saksnummer:\s*\d+\s*)?(side|page)\s+\d+\s+(av|of)\s+\d+")


def uten_bunntekst(tekst):
    """Fjerner bunnteksten fra lib/pensjonsbrev/footer.typ, så en fasittekst som brytes over to sider fortsatt er sammenhengende."""
    return BUNNTEKST.sub("", tekst)


def uten_mellomrom(tekst):
    """Fjerner alle mellomrom og linjeskift, så tekst fra fasiten kan sammenlignes med tekst brutt over linjer i PDF-en."""
    return "".join(tekst.split())


def test_mot_fasit(navn, mal, payload, fasittekster, feil):
    """Brevet laget fra kodene skal inneholde hver tekst fra fasiten."""
    status, body = render(mal, json.dumps(payload).encode())
    if status != 200 or not body.startswith(b"%PDF-"):
        sti = lagre_debug(navn, ".feil.txt", body)
        feil.append(f"{navn}: HTTP {status} fra malen '{mal}' med koder (respons i {sti})")
        return
    if not sjekk_pdf(navn, mal, body, feil):
        lagre_debug(navn, ".feil.pdf", body)
        return
    tekst = uten_mellomrom(uten_bunntekst(pdftekst(body)))
    mangler = [fasittekst for fasittekst in fasittekster if uten_mellomrom(fasittekst) not in tekst]
    if mangler:
        lagre_debug(navn, ".feil.pdf", body)
        feil.append(f"{navn}: mangler teksten fra fasiten «{mangler[0][:80]}…»")
        return
    print(f"OK   {navn} -> {mal} (inneholder fasiten)")


def hjemmeltekstvarianter():
    """Hver kode i test/fasit/hjemmeltekster.json rendret alene, og avslag med alle grunner samlet.

    Gir (navn, mal, payload med koder, tekstene fra fasiten brevet skal inneholde).
    Stans med FREMMET_FOR_SENT hoppes over fordi den kombinasjonen ikke kan oppstå.
    Opphørsgrunner uten tekst gir ingen tekst å lete etter, men brevet skal fortsatt rendres.
    """
    fasit = json.loads(FASIT_HJEMMELTEKSTER.read_text())
    felt = {"avslag": ("vedtakAvslag", "avslagsgrunner"), "stans": ("stansvedtak", "stansgrunner"), "opphør": ("vedtakOpphør", "opphørsgrunner")}
    # Datoene i fasiten for INNVILGET_TILTAKSPENGER kommer herfra; barnetillegget følger flagget i fasiten.
    # Backend sender bare tidligereInnvilgelse når den innvilgede perioden er lik avslagsperioden, så periodene er like her også.
    avslag = json.loads((DATA_DIR / "vedtakAvslag.json").read_text())
    def tidligere_innvilgelse(flagg):
        return {"fraOgMed": avslag["avslagFraOgMed"], "tilOgMed": avslag["avslagTilOgMed"], "vedtaksdato": "2024-12-20", "harBarnetillegg": flagg == "true", "tiltak": ["Arbeidstrening"]}
    for brevtype, (mal, kodefelt) in felt.items():
        base = json.loads((DATA_DIR / f"{mal}.json").read_text())
        for kode, tekster in fasit[brevtype].items():
            for flagg, tekst in tekster.items():
                if tekst is None and brevtype != "opphør":
                    continue
                payload = dict(base, **{kodefelt: [kode]})
                if brevtype == "avslag":
                    # INNVILGET_TILTAKSPENGER alene har sin egen første del og egne innholdskrav (vedtakAvslag--allerede-innvilget*).
                    if "alene" not in tekst:
                        continue
                    payload["harSøktMedBarn"] = flagg == "true"
                    payload["tidligereInnvilgelse"] = tidligere_innvilgelse(flagg)
                    tekst = tekst["alene"]
                else:
                    payload["barnetillegg"] = flagg == "true"
                yield f"{mal}--koder-{kode}-barnetillegg-{flagg}", mal, payload, [] if tekst is None else [tekst]
    base = json.loads((DATA_DIR / "vedtakAvslag.json").read_text())
    koder = list(fasit["avslag"])
    for flagg in ("false", "true"):
        payload = dict(base, avslagsgrunner=koder, harSøktMedBarn=flagg == "true", tidligereInnvilgelse=tidligere_innvilgelse(flagg))
        yield f"vedtakAvslag--koder-flere-grunner-barnetillegg-{flagg}", "vedtakAvslag", payload, [fasit["avslag"][kode][flagg]["blantFlere"] for kode in koder]
    # Uten tidligere innvilgelse faller INNVILGET_TILTAKSPENGER blant flere grunner tilbake til en tekst uten datoer.
    # Teksten står her og ikke i fasiten, fordi fasiten er nøklet på avslagskoder.
    payload = dict(base, avslagsgrunner=["INNVILGET_TILTAKSPENGER", "RETT_TIL_DAGPENGER"], harSøktMedBarn=False, tidligereInnvilgelse=None)
    yield "vedtakAvslag--koder-INNVILGET_TILTAKSPENGER-blant-flere-uten-tidligere-innvilgelse", "vedtakAvslag", payload, [
        "Du er allerede innvilget tiltakspenger.\n\nUtbetalingene dine følger vedtaket du allerede har fått."
    ]
    # INNVILGET_TILTAKSPENGER alene har sin egen første del, og teksten avhenger av tiltakene i den tidligere innvilgelsen.
    # Innholdskravene med samme navn sjekker at første del ikke blandes med den vanlige avslagsteksten.
    periode = "for perioden fra og med 1. januar 2025 til og med 10. januar 2025 i vedtak av 20. desember 2024"
    avslått = "Vi har derfor avslått søknaden din."
    def motta(ytelse):
        return f"Du vil motta {ytelse} i henhold til vedtaket om tiltakspenger av 20. desember 2024."
    alene = dict(
        base,
        avslagsgrunner=["INNVILGET_TILTAKSPENGER"],
        harSøktMedBarn=False,
        hjemler=[{"rettskilde": "TILTAKSPENGEFORSKRIFTEN", "paragraf": "7", "ledd": 1}, {"rettskilde": "ARBEIDSMARKEDSLOVEN", "paragraf": "13", "ledd": 1}],
        tilleggstekst="Du har søkt om tiltakspenger for den samme perioden som du allerede er innvilget.",
        tidligereInnvilgelse=tidligere_innvilgelse("false"),
    )
    yield "vedtakAvslag--allerede-innvilget", "vedtakAvslag", alene, [
        f"Du er allerede innvilget tiltakspenger {periode} fordi du deltar på Arbeidstrening.\n\n{avslått}\n\n{motta('tiltakspenger')}"
    ]
    flere_tiltak = dict(tidligere_innvilgelse("true"), tiltak=["Arbeidstrening", "Arbeidsforberedende trening"])
    yield "vedtakAvslag--allerede-innvilget-flere-tiltak", "vedtakAvslag", dict(alene, harSøktMedBarn=True, tidligereInnvilgelse=flere_tiltak), [
        f"Du er allerede innvilget tiltakspenger {periode} fordi du deltar på tiltakene:",
        "Arbeidstrening",
        "Arbeidsforberedende trening",
        f"{avslått}\n\n{motta('tiltakspenger og barnetillegg')}",
    ]
    # Payload fra før saksbehandling-api sendte tiltakene.
    uten_tiltak = {nøkkel: verdi for nøkkel, verdi in tidligere_innvilgelse("false").items() if nøkkel != "tiltak"}
    yield "vedtakAvslag--allerede-innvilget-uten-tiltak", "vedtakAvslag", dict(alene, tidligereInnvilgelse=uten_tiltak), [
        f"Du er allerede innvilget tiltakspenger {periode}.\n\n{avslått}\n\n{motta('tiltakspenger')}"
    ]
    # Uten tidligere innvilgelse vet vi ikke hvilket vedtak det gjelder, så teksten viser avslagsperioden og ikke vedtakets periode.
    yield "vedtakAvslag--allerede-innvilget-uten-tidligere-innvilgelse", "vedtakAvslag", dict(alene, tidligereInnvilgelse=None), [
        "Du har allerede fått innvilget tiltakspenger for hele eller deler av perioden fra og med 1. januar 2025 til og med 10. januar 2025, og vi avslår derfor søknaden din.\n\nUtbetalingene dine følger det som allerede er innvilget."
    ]


def hjemlervarianter():
    """Hvert tilfelle i test/fasit/hjemler.json rendret med hjemler.

    Gir (navn, mal, payload med hjemler, setningen om de samlede hjemlene fra fasiten).
    """
    base = json.loads((DATA_DIR / "vedtakAvslag.json").read_text())
    for nummer, tilfelle in enumerate(json.loads(FASIT_HJEMLER.read_text()), start=1):
        payload = dict(base, avslagsgrunner=tilfelle["avslagsgrunner"], harSøktMedBarn=tilfelle["harSøktMedBarn"], hjemler=tilfelle["hjemler"])
        yield f"vedtakAvslag--hjemler-{nummer}", "vedtakAvslag", payload, [tilfelle["hjemlerTekst"]]


def tekstfeltvarianter():
    """Standarddatasettene med valgtHjemmelTekst og hjemlerTekst lagt til, som malene ikke lenger bruker.

    Gir (navn, mal, payload uten tekstfeltene, payload med tekstfeltene, hva som er endret).
    """
    tekstfelt = {"valgtHjemmelTekst": ["Denne teksten skal ikke stå i brevet."], "hjemlerTekst": "Denne setningen skal ikke stå i brevet."}
    for mal in ("vedtakAvslag", "stansvedtak", "vedtakOpphør"):
        payload = json.loads((DATA_DIR / f"{mal}.json").read_text())
        yield f"{mal}--med-tekstfelt", mal, payload, dict(payload, **tekstfelt), "tekstfeltene"


def test_samme_tekst(navn, mal, referanse, variant, endring, feil):
    """Endringen i payloaden skal ikke ha noen virkning på teksten i brevet."""
    status, body = render(mal, json.dumps(variant).encode())
    if status != 200 or not body.startswith(b"%PDF-"):
        sti = lagre_debug(navn, ".feil.txt", body)
        feil.append(f"{navn}: HTTP {status} fra malen '{mal}' med {endring} (respons i {sti})")
        return
    status, referansebody = render(mal, json.dumps(referanse).encode())
    if status != 200:
        feil.append(f"{navn}: HTTP {status} fra malen '{mal}' uten {endring}")
        return
    if pdftekst(body) != pdftekst(referansebody):
        lagre_debug(navn, ".variant.pdf", body)
        lagre_debug(navn, ".referanse.pdf", referansebody)
        feil.append(f"{navn}: {endring} endret brevet")
        return
    print(f"OK   {navn} -> {mal} ({endring} uten virkning)")


def ukjente_koder():
    """Payloader med en kode malene ikke kjenner, for eksempel Kotlin-navnet på enumen, eller uten koder."""
    for mal, kodefelt in (("vedtakAvslag", "avslagsgrunner"), ("stansvedtak", "stansgrunner"), ("vedtakOpphør", "opphørsgrunner")):
        payload = json.loads((DATA_DIR / f"{mal}.json").read_text())
        payload[kodefelt] = ["Livsoppholdytelser"]
        yield f"{mal}--ukjent-kode", mal, payload
        # Mangler kodene, skal malen stoppe i stedet for å lage et brev uten begrunnelse.
        uten_koder = {nøkkel: verdi for nøkkel, verdi in payload.items() if nøkkel != kodefelt}
        yield f"{mal}--uten-koder", mal, uten_koder
    # Avslag med flere grunner: uten hjemler, og med ukjent rettskilde.
    payload = json.loads((DATA_DIR / "vedtakAvslag.json").read_text())
    payload.pop("hjemler")
    yield "vedtakAvslag--uten-hjemler", "vedtakAvslag", payload
    hjemler = [{"rettskilde": "FOLKETRYGDLOVEN", "paragraf": "11", "ledd": None}]
    yield "vedtakAvslag--ukjent-rettskilde", "vedtakAvslag", dict(payload, hjemler=hjemler)
    # Journalnotatet setter overskriften ut fra begrunnelsestypen, så en ukjent type skal ikke gi en begrunnelse uten overskrift.
    payload = json.loads((DATA_DIR / "journalnotat.json").read_text())
    payload["begrunnelser"][0]["type"] = "Vilkårsvurdering"
    yield "journalnotat--ukjent-begrunnelsestype", "journalnotat", payload
    # Søknaden skal ikke vise et oppholdssted den ikke kjenner som om barnet bodde et annet sted.
    payload = json.loads((DATA_DIR / "soknad.json").read_text())
    payload["spørsmålsbesvarelser"]["barnetillegg"]["registrerteBarnSøktBarnetilleggFor"][0]["oppholdssted"] = "Norge"
    yield "soknad--ukjent-oppholdssted", "soknad", payload


def test_ukjent_kode(navn, mal, payload, feil):
    """En ukjent eller manglende kode skal stoppe rendringen, så et brev aldri sendes uten begrunnelse."""
    status, body = render(mal, json.dumps(payload).encode())
    if status == 200:
        feil.append(f"{navn}: malen '{mal}' rendret brevet selv om koden er ukjent eller mangler")
        return
    print(f"OK   {navn} -> {mal} (avvist med HTTP {status}: {body.decode(errors='replace')[:300]})")


def test_ferdig_datotekst(feil):
    mal = "vedtakInnvilgelse"
    payload = json.loads((DATA_DIR / f"{mal}.json").read_text())
    payload["datoForUtsending"] = "31. januar 2025"
    status, _ = render(mal, json.dumps(payload).encode())
    if status == 200:
        feil.append("dato-format--ferdig-tekst: malen godtok ferdigformatert dato i datoForUtsending")
        return
    print(f"OK   dato-format--ferdig-tekst -> {mal} (avvist med HTTP {status})")


def test_payload(navn, payload, feil):
    mal = malnavn(navn)
    if not (TEMPLATE_DIR / f"{mal}.typ").is_file():
        feil.append(f"{navn}: fant ingen mal '{mal}.typ' (sjekk DATASETT_TIL_MAL i run-tests.py)")
        return

    status, body = render(mal, payload)
    if status != 200:
        sti = lagre_debug(navn, ".feil.txt", body)
        feil.append(f"{navn}: HTTP {status} fra malen '{mal}' (respons i {sti})")
        return
    if not body.startswith(b"%PDF-"):
        sti = lagre_debug(navn, ".feil.bin", body)
        feil.append(f"{navn}: responsen er ikke en PDF (respons i {sti})")
        return

    if not sjekk_pdf(navn, mal, body, feil):
        lagre_debug(navn, ".feil.pdf", body)
        return

    print(f"OK   {navn} -> {mal} ({len(body)} bytes)")


def main():
    vent_på_server()

    datafiler = sorted(DATA_DIR.glob("*.json")) + sorted(VARIANT_DIR.glob("*.json"))
    if not datafiler:
        print("FEIL: fant ingen testdata.")
        sys.exit(1)

    feil = []
    for datafil in datafiler:
        test_datasett(datafil, feil)

    fasitvarianter = list(hjemmeltekstvarianter()) + list(hjemlervarianter())
    for variant in fasitvarianter:
        test_mot_fasit(*variant, feil)

    samme_tekst = list(tekstfeltvarianter())
    for variant in samme_tekst:
        test_samme_tekst(*variant, feil)

    ukjente = list(ukjente_koder())
    for variant in ukjente:
        test_ukjent_kode(*variant, feil)

    test_ferdig_datotekst(feil)

    antall = len(datafiler) + len(fasitvarianter) + len(samme_tekst) + len(ukjente) + 1
    print(f"\n{antall - len(feil)}/{antall} datasett ok")
    if feil:
        for f in feil:
            print(f"FEIL {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
