#import "/lib/mod.typ": *
#import "/lib/meldekortvedtakComponents.typ": *

#let data = json("/data/tpts/meldekortvedtak.json")
#assert(data.meldeperioder.len() > 0, message: "Meldekortvedtaket mangler meldeperioder")
#show: apply-styles
#show: page-setup(data)

#let title = "Vedtaksbrev for Tiltakspenger"
#show: dokument(title)
#show: innholdsheader(data)

#let meldeperioder = data.meldeperioder
#let harKorrigering = meldeperioder.any(mp => mp.korrigering)
#let ytelse = if meldeperioder.any(mp => mp.harBarnetillegg) [tiltakspenger og barnetillegg] else [tiltakspenger]
#let totalDifferanse = data.at("totalDifferanse", default: meldeperioder.map(mp => mp.beløpDiff).sum())

#if data.erAutomatiskBehandlet and harKorrigering [
    = Automatisk korrigering av tiltakspengene dine
] else if data.erAutomatiskBehandlet [
    = Automatisk beregning av tiltakspengene dine
] else if harKorrigering [
    = Vi har endret beregningen av tiltakspengene dine
] else [
    = Vi har beregnet tiltakspengene dine
]

#h2("Vedtak")
#if meldeperioder.len() == 1 {
    let mp = meldeperioder.first()
    if mp.korrigering {
        brødtekst[Vi har beregnet tiltakspengene dine på nytt for perioden #mv-periode(mp.periode). Du får nå *#kroner(mp.beløp) kroner* i #ytelse for perioden. #mv-endring(mp.beløpDiff)]
    } else {
        brødtekst[Du får *#kroner(mp.beløp) kroner* i #ytelse for perioden #mv-periode(mp.periode).]
    }
} else {
    brødtekst[Du får #ytelse for disse periodene:]
    list(..meldeperioder.map(mp => if mp.korrigering [
        #mv-periode(mp.periode, stor: true): *#kroner(mp.beløp) kroner*.
        Vi har beregnet perioden på nytt. #mv-endring(mp.beløpDiff)
    ] else [
        #mv-periode(mp.periode, stor: true): *#kroner(mp.beløp) kroner*.
    ]))
    if harKorrigering and totalDifferanse > 0 {
        brødtekst[Til sammen får du utbetalt #kroner(totalDifferanse) kroner nå.]
    }
}
#if totalDifferanse < 0 {
    if meldeperioder.len() == 1 {
        brødtekst[Det betyr at du har fått utbetalt #kroner(-totalDifferanse) kroner for mye.]
    } else {
        brødtekst[Til sammen har du fått utbetalt #kroner(-totalDifferanse) kroner for mye.]
    }
}

#if data.tiltak.len() > 1 {
    brødtekst[Du får tiltakspenger fordi du deltar på tiltakene:]
    list(..data.tiltak.map(navn => [#navn]))
} else if data.tiltak.len() == 1 {
    brødtekst[Du får tiltakspenger fordi du deltar på #data.tiltak.first().]
}

#if not data.erAutomatiskBehandlet and "brevTekst" in data and data.brevTekst != none and data.brevTekst != "" [
    #h2("Slik har vi vurdert saken din")
    #brødtekst[#medLinjeskift(data.brevTekst)]
]

#brødtekst[Vedtaket er gjort etter arbeidsmarkedsloven § 13 første ledd og tiltakspengeforskriften §§ 3, 5, 6, 10 og 11.]

#h2(if data.erAutomatiskBehandlet { "Slik er utbetalingen beregnet" } else { "Slik har vi beregnet utbetalingen" })
#brødtekst[Vi beregner utbetalingen ut fra opplysningene på meldekortet ditt. Tabellene viser hva du får for hver dag, i kroner. Andel av sats viser hvor stor del av dagsatsen du får. Ved fravær kan du få redusert sats eller ingen utbetaling for dagen.]
#if harKorrigering {
    brødtekst[Når vi har endret noe for en dag, står den nye verdien i fet skrift og den gamle verdien under.]
}

// Overskrift, tabell og sum holdes samlet, så en meldeperiode ikke deles over to sider.
#for mp in meldeperioder {
    block(breakable: false, above: space-26)[
        #if mp.korrigering {
            h3[Korrigert meldekort #mv-periode(mp.periode)]
        } else {
            h3[Meldekort #mv-periode(mp.periode)]
        }
        #meldekortvedtakTabell(mp)
        #meldekortvedtakSum(mp)
    ]
}

#h2("Følg med på utbetalingene dine")
#brødtekst[Du kan se utbetalingene dine på #navLenke("nav.no/utbetalinger")[nav.no/utbetalinger]. Du må fortsatt sende meldekort hver 14. dag så lenge du får tiltakspenger.]
#brødtekst("Hvis du har fått utbetalt for mye fordi du ikke har meldt fra om endringer i din livssituasjon, må du vanligvis betale tilbake pengene. Det er derfor viktig at du selv følger med på utbetalinger fra Nav og melder fra om eventuelle feil.")

#show: vedtaksinfo
#show: if data.erAutomatiskBehandlet {
    body => {
        block(above: space-32, below: space-40)[Automatisk behandlet]
        body
    }
} else { signatur(data) }
