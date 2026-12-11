#import "/lib/mod.typ": *

// Meldekort fylt ut i den nye utfyllingsflyten i meldekort-frontend, der alle dagene fylles ut i ett steg.
// Tekstene gjengir det brukeren så i flyten, og må holdes i takt med tekstene i meldekort-frontend.
#let data = json("/data/tpts/meldekort-v2.json")
#show: apply-styles
#show: page-setup(data)

#let title = "Meldekort for tiltakspenger"
#show: dokument(title)

#let antallDager = data.antallTiltaksdager

#block(below: space-26, width: 100%)[
    #brevlogo

    #personinfo(
        ..personaliaFelt(data.personalia),
        saksnummer: data.saksnummer,
        dokumentdato: if data.at("mottatt", default: none) != none [Mottatt: #tidspunkt(data.mottatt)],
    )

    = #title

    #h2([Meldekort for uke #data.uke1 og #data.uke2])
    #brødtekst[#data.periode.fraOgMed - #data.periode.tilOgMed]

    #brødtekst[
        Ta kontakt med Nav hvis du er usikker på hvordan du skal fylle ut meldekortet (#navLenke("nav.no/kontaktoss")[nav.no/kontaktoss]).
    ]
    #brødtekst[
        For å få utbetalt tiltakspenger må du som deltar på tiltak hos Nav, sende meldekort hver 14. dag. Vi bruker informasjonen til å regne ut hvor mye du skal ha utbetalt i tiltakspenger. Utbetalingen skjer normalt automatisk.
    ]
    #brødtekst[
        Vi deler informasjon fra meldekortet med andre systemer i Nav fordi informasjonen har betydning for oppfølgingen du får av Nav.
    ]

    #h3([Takk for at du er ærlig])
    #brødtekst[Det er viktig at du gir oss riktige opplysninger.]
    #brødtekst[Les mer om viktigheten av å gi riktige opplysninger (#navLenke("nav.no/endringer")[nav.no/endringer]).]
]

#block(below: space-26)[
    #h2([Fyll ut meldekort])
    #brødtekst[Du har #antallDager tiltaksdag#if antallDager != 1 [er] i denne perioden.]
    #brødtekst[Fyll ut meldekortet. Velg hva du har gjort i perioden.]

    #h3([Er du usikker på hva du skal velge?])
    #shadowBox[
        #brødtekst[*Når skal jeg velge «deltatt»?*]
        - #brødtekst[Du skal velge «deltatt» hvis du har deltatt i tiltaket som avtalt. Dette gjelder også dager du har gjennomført avtalt egenaktivitet som en del av tiltaket.]

        #brødtekst[*Når skal jeg velge «egen sykdom»?*]
        - #brødtekst[Du skal velge «egen sykdom» hvis du har vært for syk til å kunne delta på tiltaksdagen. Du kan ha rett til tiltakspenger når du er syk. Det er derfor viktig at du melder om dette.]
        - #brødtekst[Du får utbetalt full stønad de 3 første dagene du er syk. Er du syk mer enn 3 dager, får du utbetalt 75 prosent av full stønad resten av arbeidsgiverperioden (de første 16 virkedagene du er syk).]
        - #brødtekst[Du må ha sykmelding for å ha rett til tiltakspenger i mer enn 3 dager.]

        #brødtekst[*Når skal jeg velge «sykt barn eller syk barnepasser»?*]
        - #brødtekst[Du skal velge «sykt barn eller syk barnepasser» hvis du ikke kunne delta på tiltaksdagen fordi barnet ditt eller barnets barnepasser var syk.]
        - #brødtekst[Det er de samme reglene som gjelder for sykt barn/barnepasser som ved egen sykdom. Det vil si at du har rett til full utbetaling de 3 første dagene og 75 prosent resten av arbeidsgiverperioden (de første 16 virkedagene).]
        - #brødtekst[Du må sende legeerklæring for barnet ditt eller bekreftelse fra barnepasseren fra dag 4 for å ha rett til tiltakspenger i mer enn 3 dager.]

        #brødtekst[*Når skal jeg velge «annet fravær»?*]
        - #brødtekst[Du skal velge «annet fravær» hvis du har vært fraværende hele eller deler av den aktuelle tiltaksdagen.]
        - #brødtekst[Du skal føre «annet fravær» hvis du ikke har gjennomført avtalt aktivitet eller egenaktivitet som er en del av tiltaket.]
        - #brødtekst[Du skal velge «annet fravær» hvis du har arbeidet i stedet for å delta på tiltaket. For eksempel: Du har avtalt tiltakstid 09–15 og arbeidet fra 09–10 i stedet for å delta hele den avtalte tiden på tiltaket.]
        - #brødtekst[Du skal velge «annet fravær» hvis du har hatt fri/ferie utenom planlagt ferieperiode for tiltaket.]
        - #brødtekst[Du skal velge «annet fravær» hvis du venter på godkjenning av fravær. Du kan endre meldekortet senere når fraværet er godkjent av Nav-veilederen din.]

        #brødtekst[*Når skal jeg velge «lønnet arbeid»?*]
        - #brødtekst[Du deltar i et oppfølgingstiltak og veileder i tiltaket følger deg opp i det lønnede arbeidsforholdet. Du har dermed lønnet arbeid som en del av oppfølgingen i tiltaket ditt.]

        #brødtekst[Eksempler:]
        - #brødtekst[Du deltar i tiltaket Oppfølging eller Arbeid med støtte. Tiltaket innebærer oppmøte, men mest egenaktivitet. Du har fått lønnet arbeid 2 dager i uken og arbeider både dag og kveld. Veileder i tiltaket følger deg opp i arbeidsforholdet. Arbeidet er dermed en del av oppfølgingen i tiltaket ditt. Du har derfor ikke rett til tiltakspenger for dagene med lønnet arbeid, uavhengig av om arbeidet gjennomføres på dagtid eller kveldstid.]
        - #brødtekst[Du får ordinær lønn for tiden du deltar i tiltaket, for eksempel fra arbeidsgiveren der du gjennomfører arbeidstrening.]
        - #brødtekst[Du er i fag- og yrkesopplæring og har startet i lønnet arbeid som lærling. Du må velge «lønnet arbeid som en del av tiltaket» de dagene du mottar lærlinglønn.]

        #brødtekst[*Når skal jeg velge «sterke velferdsgrunner eller jobbintervju»?*]
        - #brødtekst[Du skal velge dette alternativet hvis Nav har godkjent at du har fravær fra tiltaket denne dagen på grunn av:]
            - #brødtekst[jobbintervju]
            - #brødtekst[timeavtaler i det offentlige hjelpeapparatet]
            - #brødtekst[begravelse eller bisettelse i den nærmeste familien din]
            - #brødtekst[andre sterke velferdsgrunner]
        - #brødtekst[Det er kun Nav-veilederen din som kan godkjenne fraværet, ikke tiltaksarrangøren.]
    ]

    #h3([Velg hva du gjorde denne dagen])
    - #brødtekst[*Deltatt:* Du har deltatt i tiltaket som avtalt. Husk at egenaktiviteter som inngår i tiltaket skal registreres som deltatt.]
    - #brødtekst[*Fravær på grunn av egen sykdom:* Du deltok ikke i tiltaket fordi du var syk.]
    - #brødtekst[*Sykt barn eller syk barnepasser*]
    - #brødtekst[*Annet fravær:* Du var borte hele eller deler av tiltaksdagen eller gjennomførte ikke avtalt aktivitet.]
    - #brødtekst[*Lønnet arbeid som en del av tiltaket (ikke tiltakspenger):* Du har vært i lønnet arbeid hos en arbeidsgiver og det lønnede arbeidsforholdet er en del av tiltaket.]
    - #brødtekst[*Godkjent fravær av sterke velferdsgrunner eller jobbintervju:* Du har hatt fravær som er godkjent av veilederen din på Nav-kontoret, for eksempel på grunn av legetime, begravelse, sykdom i nær familie eller jobbintervju.]
]

#block(below: space-26)[
    #h2([Se over og send inn meldekort])

    #h3([Oppsummering])
    #meldekortOppsummering(
        data.uker,
        (
            deltatt: "Dager du deltok på tiltaket:",
            fravær: "Dager du var borte fra tiltaket i perioden:",
            lønn: "Dager med lønnet arbeid som en del av tiltaket:",
            ukeTittel: uke => [Uke #uke.ukenummer (#uke.fraOgMed - #uke.tilOgMed)],
        ),
        meldekortLabelsNo,
    )
    #bekreftet[Jeg bekrefter at jeg har gitt riktige opplysninger.]
]
