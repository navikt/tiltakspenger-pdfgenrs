#import "/lib/mod.typ": *

#let data = json("/data/tpts/meldekort-korrigert-en.json")
#show: apply-styles
#show: page-setup(data)

#let title = "Edited employment status form for employment scheme benefits"
#show: dokument(title, lang: "en")

#let labels = meldekortLabelsEn + ("DELTATT_MED_LØNN_I_TILTAKET": "Paid work")

#block(below: space-26, width: 100%)[
    #brevlogo

    #personinfo(
        ..personaliaFelt(data.personalia),
        saksnummer: data.saksnummer,
        dokumentdato: if data.at("mottatt", default: none) != none [Received: #engelskTidspunkt(data.mottatt)],
        språk: språkinnstillinger-en,
    )

    = Employment status form for employment scheme benefits

    #h2([#data.periode.fraOgMed - #data.periode.tilOgMed (weeks #(data.uke1)-#(data.uke2))])
]

#block(below: space-26)[
    #h2([Edit employment status form])

    #shadowBox[
        #h3("When do I select “paid work”?")
        #brødtekst[If you do paid work (not employment scheme benefits) as part of your programme, select “paid work”.]
    ]

    #shadowBox[
        #h3("When do I select “sick”?")
        #brødtekst[*Sick*]
        - #brødtekst[Select “own illness” if you were too sick to take part in the employment scheme. You can still get benefits when you are sick, so it is important to report this.]
        - #brødtekst[You get full payment for the first 3 days you are sick. If you are sick for more than 3 days, you get 75 percent of full payment for the rest of the first 16 working days (the employer liability period).]
        - #brødtekst[You need a doctor’s note (medical certificate) to get benefits for more than 3 days.]

        #brødtekst[*Sick child or sick child carer*]
        - #brødtekst[Select “sick child or sick child carer” if you could not take part because your child or child carer was sick.]
        - #brødtekst[The same rules apply as when you are sick yourself. You get full payment for the first 3 days, and 75 percent for the rest of the first 16 working days (the employer liability period).]
        - #brødtekst[From day 4, you must send a doctor’s note for your child, or a note from your child carer, to get benefits for more than 3 days.]
    ]

    #shadowBox[
        #h3("When do I select absence?")
        #brødtekst[*Strong welfare reasons or job interview*]
        - #brødtekst[Select this option if Nav has approved your absence from the programme on this day because of:]
            - #brødtekst[a job interview]
            - #brødtekst[an appointment with public health or support services]
            - #brødtekst[a funeral or memorial service for close family]
            - #brødtekst[other serious personal or family reasons (strong welfare reasons)]
        - #brødtekst[Only your Nav counsellor can approve the absence — not the programme provider.]

        #brødtekst[*Other absence*]
        - #brødtekst[You were absent for all or part of a scheme day.]
        - #brødtekst[You did not attend the agreed programme or activity, or did not do other activities agreed with Nav.]
        - #brødtekst[You worked instead of taking part in the scheme. Example: Your agreed time is 09:00–15:00, and you worked 09:00–10:00 instead of attending for the full agreed time.]
        - #brødtekst[You took time off or went on holiday outside the scheduled holiday periods.]
        - #brødtekst[You are waiting for Nav to approve your absence. You can change the form later once your Nav counsellor has approved it.]
    ]
]

#block(below: space-26)[
    #h2([How to edit your employment status form])
    #brødtekst[
        Below, you can see what you reported before. Change the days where the information is wrong. After you submit, Nav will review your changes before making any adjustment to your payment.
    ]
]

#block(below: space-26)[
    #h3([Summary of edited employment status form])
    #meldekortTabell(data.dager, labels)
    #bekreftet[I confirm that the above information is correct.]
]
