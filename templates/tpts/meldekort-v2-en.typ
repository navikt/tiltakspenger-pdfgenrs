#import "/lib/mod.typ": *

// Engelsk versjon av meldekort-v2.typ.
// Tekstene gjengir det brukeren så i flyten, og må holdes i takt med tekstene i meldekort-frontend.
#let data = json("/data/tpts/meldekort-v2-en.json")
#show: apply-styles
#show: page-setup(data)

#let title = "Employment status form for employment scheme benefits"
#show: dokument(title, lang: "en")

#let antallDager = data.antallTiltaksdager

#block(below: space-26, width: 100%)[
    #brevlogo

    #personinfo(
        ..personaliaFelt(data.personalia),
        saksnummer: data.saksnummer,
        dokumentdato: if data.at("mottatt", default: none) != none [Received: #engelskTidspunkt(data.mottatt)],
        språk: språkinnstillinger-en,
    )

    = #title

    #h2([Employment status form for week #data.uke1 and #data.uke2])
    #brødtekst[#data.periode.fraOgMed - #data.periode.tilOgMed]

    #brødtekst[
        Please contact Nav if you are not sure how to fill out the employment status form (#navLenke("nav.no/kontaktoss")[nav.no/kontaktoss]).
    ]
    #brødtekst[
        To receive employment scheme benefits, all scheme participants must submit an employment status form every 14 days. We use this information to calculate your employment scheme benefits. The payment is normally processed automatically.
    ]
    #brødtekst[
        We share the information you provide in the employment status form with other systems within Nav, because this information is relevant for the follow-up you receive from Nav.
    ]

    #h3([Thank you for being honest])
    #brødtekst[It is important that you give us correct information.]
    #brødtekst[Read more about the importance of giving correct information (#navLenke("nav.no/endringer")[nav.no/endringer]).]
]

#block(below: space-26)[
    #h2([Fill out the employment status form])
    #brødtekst[You have #antallDager day#if antallDager != 1 [s] with employment scheme activities in this period.]
    #brødtekst[Fill out the employment status form. Select what you did during the period.]

    #h3([Not sure which option to choose?])
    #shadowBox[
        #brødtekst[*When do I select “participated”?*]
        - #brødtekst[Please select “participated” if you participated in the employment scheme as agreed. This also applies to days when you carried out agreed self-directed activities as part of the employment scheme.]

        #brødtekst[*When do I select “illness”?*]
        - #brødtekst[Please select “sick” if you were too sick to participate in the employment scheme activity. You may be entitled to employment scheme benefits when you are sick. It is therefore very important that you specify this on the form.]
        - #brødtekst[You will be paid the full benefit for the first 3 days you are sick. If you are sick more than 3 days, you will receive 75 percent of the full benefit payment for the rest of the employer liability period. An employer liability period is a total of 16 business days.]
        - #brødtekst[You need a medical certificate in order to be entitled to employment scheme benefits beyond 3 days.]

        #brødtekst[*When do I select “sick child or sick child carer”?*]
        - #brødtekst[Please select “Sick child or child carer” if you were unable to participate because your child or your child carer was sick.]
        - #brødtekst[The same rules apply when your child or child carer is sick as when you are sick. This means you are entitled to full payment for the first three days and then 75 percent for the rest of the employer liability period.]
        - #brødtekst[You must submit a medical certificate for your child or a certificate from your child carer from day 4 in order to be entitled to employment scheme benefits beyond 3 days.]

        #brødtekst[*When do I select “other absence”?*]
        - #brødtekst[Please select “other absence” if you were absent for all or part of a day with employment scheme activities.]
        - #brødtekst[Please select “other absence” if you did not carry out the agreed activity or self-directed activity that is part of the employment scheme.]
        - #brødtekst[Please select “other absence” if you worked instead of participating in employment scheme activities. For example: Your agreed employment scheme participation is from 09:00 to 15:00, and you worked from 09:00 to 10:00 instead of participating in employment scheme activities the entire day.]
        - #brødtekst[Please select “other absence” if you took time off/went on holiday outside of the scheduled holiday periods for the employment scheme.]
        - #brødtekst[Please select “other absence” if you are waiting for approval of your absence. You can always change your employment status form later after your Nav counsellor has approved your absence.]

        #brødtekst[*When do I select “paid work”?*]
        - #brødtekst[You participate in a follow-up scheme and your counsellor in the scheme follows you up in the paid employment. This means you have paid work as part of the follow-up in your employment scheme.]

        #brødtekst[Examples:]
        - #brødtekst[You participate in the employment scheme Oppfølging or Arbeid med støtte. The scheme involves attendance, but mostly self-directed activities. You have been given paid work 2 days a week and work both day and evening. Your counsellor in the scheme follows you up in the employment. The work is therefore part of the follow-up in your employment scheme. You are therefore not entitled to employment scheme benefits for the days with paid work, regardless of whether the work is carried out during the day or in the evening.]
        - #brødtekst[You receive ordinary pay for the time you participate in the employment scheme, for example from the employer where you carry out work training.]
        - #brødtekst[You are in vocational education and training and have started paid work as an apprentice. You must select “paid work as part of the employment scheme” on the days you receive apprentice pay.]

        #brødtekst[*When do I select “strong welfare reasons or job interview”?*]
        - #brødtekst[You should choose this option if Nav has approved your absence from the programme on this day due to:]
            - #brødtekst[a job interview]
            - #brødtekst[appointments with public support services]
            - #brødtekst[a funeral or memorial service for an immediate family member]
            - #brødtekst[other strong welfare reasons]
        - #brødtekst[Only your Nav counsellor can approve the absence — not the programme provider.]
    ]

    #h3([Select what you did this day])
    - #brødtekst[*Participated:* You participated in the employment scheme as agreed. Remember that self-directed activities that are part of the employment scheme should be reported as participated.]
    - #brødtekst[*Absence due to own illness:* You did not participate in the employment scheme because you were sick.]
    - #brødtekst[*Sick child or sick child carer*]
    - #brødtekst[*Other absence:* You were absent for all or part of the day, or did not carry out the agreed activity.]
    - #brødtekst[*Paid work as part of the employment scheme (not employment scheme benefits):* You have been in paid work for an employer, and the paid employment is part of the employment scheme.]
    - #brødtekst[*Approved absence due to strong welfare reasons or job interview:* You have had absence approved by your counsellor at the Nav office, for example due to a doctor’s appointment, a funeral, illness in your immediate family or a job interview.]
]

#block(below: space-26)[
    #h2([Review and submit the employment status form])

    #h3([Summary])
    #meldekortOppsummering(
        data.uker,
        (
            deltatt: "Days you participated in the employment scheme:",
            fravær: "Days you were absent from the employment scheme in the period:",
            lønn: "Days with paid work as part of the employment scheme:",
            ukeTittel: uke => [Week #uke.ukenummer (#uke.fraOgMed - #uke.tilOgMed)],
        ),
        meldekortLabelsEn,
    )
    #bekreftet[I confirm that I have provided correct information.]
]
