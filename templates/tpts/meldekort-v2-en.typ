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

    #h2([Employment status form for weeks #data.uke1 and #data.uke2])
    #brødtekst[#data.periode.fraOgMed - #data.periode.tilOgMed]

    #brødtekst[
        Contact Nav if you are not sure how to fill out the employment status form (#navLenke("nav.no/kontaktoss")[nav.no/kontaktoss]).
    ]
    #brødtekst[
        To get employment scheme benefits, you must submit an employment status form every 14 days. We use this information to calculate your payment. Payments are usually processed automatically.
    ]
    #brødtekst[
        We share the information from your form with other systems in Nav because it is used for the follow-up you get from Nav.
    ]

    #h3([Thank you for being honest])
    #brødtekst[It is important that you give us correct information.]
    #brødtekst[Read more about why you must give correct information (#navLenke("nav.no/endringer/en")[nav.no/endringer/en]).]
]

#block(below: space-26)[
    #h2([Fill out the employment status form])
    #brødtekst[You have #antallDager day#if antallDager != 1 [s] with employment scheme activities in this period.]
    #brødtekst[Fill out the employment status form. Select what you did during the period.]

    #h3([Not sure which option to choose?])
    #shadowBox[
        #brødtekst[*When do I select “participated”?*]
        - #brødtekst[Select “participated” if you took part in the scheme as agreed. This includes days when you did agreed self-directed activities as part of the scheme.]

        #brødtekst[*When do I select “own illness”?*]
        - #brødtekst[Select “own illness” if you were too sick to take part in the employment scheme. You can still get benefits when you are sick, so it is important to report this.]
        - #brødtekst[You get full payment for the first 3 days you are sick. If you are sick for more than 3 days, you get 75 percent of full payment for the rest of the first 16 working days (the employer liability period).]
        - #brødtekst[You need a doctor’s note (medical certificate) to get benefits for more than 3 days.]

        #brødtekst[*When do I select “sick child or sick child carer”?*]
        - #brødtekst[Select “sick child or sick child carer” if you could not take part because your child or child carer was sick.]
        - #brødtekst[The same rules apply as when you are sick yourself. You get full payment for the first 3 days, and 75 percent for the rest of the first 16 working days (the employer liability period).]
        - #brødtekst[From day 4, you must send a doctor’s note for your child, or a note from your child carer, to get benefits for more than 3 days.]

        #brødtekst[*When do I select “other absence”?*]
        - #brødtekst[You were absent for all or part of a scheme day.]
        - #brødtekst[You did not do the agreed activity or self-directed activity that is part of the scheme.]
        - #brødtekst[You worked instead of taking part in the scheme. Example: Your agreed time is 09:00–15:00, and you worked 09:00–10:00 instead of attending for the full agreed time.]
        - #brødtekst[You took time off or went on holiday outside the scheduled holiday periods.]
        - #brødtekst[You are waiting for Nav to approve your absence. You can change the form later once your Nav counsellor has approved it.]

        #brødtekst[*When do I select “paid work”?*]
        - #brødtekst[You are in a follow-up scheme, and your counsellor supports you in your paid job. This means the paid work is part of your scheme.]

        #brødtekst[Examples:]
        - #brødtekst[You are in the scheme “Oppfølging” or “Arbeid med støtte”. The scheme includes in-person meetings, but mostly self-directed activities. You have paid work 2 days a week, working both day and evening, and your counsellor supports you in the job. The work is part of your scheme. You cannot get employment scheme benefits for days you do paid work, even if you work in the evening.]
        - #brødtekst[You get regular pay for the time you take part in the scheme, for example from the employer where you do work training.]
        - #brødtekst[You are in vocational training and have started paid work as an apprentice. Select “paid work as part of the employment scheme” on the days you get apprentice pay.]

        #brødtekst[*When do I select “strong welfare reasons or job interview”?*]
        - #brødtekst[Select this option if Nav has approved your absence from the programme on this day because of:]
            - #brødtekst[a job interview]
            - #brødtekst[an appointment with public health or support services]
            - #brødtekst[a funeral or memorial service for close family]
            - #brødtekst[other serious personal or family reasons (strong welfare reasons)]
        - #brødtekst[Only your Nav counsellor can approve the absence — not the programme provider.]
    ]

    #h3([Select what you did on this day])
    - #brødtekst[*Participated:* You took part in the employment scheme as agreed. Self-directed activities that are part of the scheme also count as participated.]
    - #brødtekst[*Absence due to own illness:* You did not participate in the employment scheme because you were sick.]
    - #brødtekst[*Sick child or sick child carer*]
    - #brødtekst[*Other absence:* You were absent for all or part of the day, or did not do the agreed activity.]
    - #brødtekst[*Paid work as part of the employment scheme (not employment scheme benefits):* You did paid work for an employer, and this job is part of your employment scheme.]
    - #brødtekst[*Approved absence due to strong welfare reasons or job interview:* Your Nav counsellor has approved your absence, for example for a doctor’s appointment, a funeral, illness in your close family, or a job interview.]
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
