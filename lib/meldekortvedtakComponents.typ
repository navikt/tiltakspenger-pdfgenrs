#import "/lib/styles.typ": *
#import "/lib/typography.typ": *
#import "/lib/format.typ": dato, kroner, ukedagOgDato
#import "/lib/spraak.typ": språkinnstillinger-nb
#import "/lib/pensjonsbrev/content/table.typ": letter-table

/*
Komponenter for meldekortvedtaket, som kan gjelde flere meldeperioder i én behandling, også korrigeringer.
`beløp` er det nye beløpet for meldeperioden med barnetillegg, og `beløpDiff` er endringen fra forrige beregning (lik `beløp` uten korrigering).
*/

#let mv-periode(periode, stor: false) = [#if stor [Fra] else [fra] og med #dato(periode.fraOgMed) til og med #dato(periode.tilOgMed)]

#let mv-endring(beløpDiff) = if beløpDiff > 0 [
    Det er #kroner(beløpDiff) kroner mer enn før.
] else if beløpDiff < 0 [
    Det er #kroner(-beløpDiff) kroner mindre enn før.
] else [
    Det er det samme som før.
]

// En dag skal kun markeres som endret ved korrigering, og aldri når den korrigeres til "Ikke besvart"/"Ikke tiltaksdag".
#let mv-skal-markeres(dag, korrigering) = {
    korrigering and dag.harEndring and dag.status.gjeldende != "Ikke besvart" and dag.status.gjeldende != "Ikke tiltaksdag"
}

// Endret verdi: ny verdi i fet skrift og forrige verdi på linjen under, så de ikke flyter sammen i smale kolonner.
#let mv-verdi(felt, endret, format) = if endret and felt.harEndring and felt.forrige != none [
    *#format(felt.gjeldende)*\
    Før: #format(felt.forrige)
] else [
    #format(felt.gjeldende)
]

#let mv-dag-celler(dag, korrigering, harBarnetillegg) = {
    let endret = mv-skal-markeres(dag, korrigering)
    let celler = (
        box(ukedagOgDato(dag.dato)),
        mv-verdi(dag.status, endret, s => s),
        mv-verdi(dag.beløp, endret, kroner),
    )
    if harBarnetillegg {
        celler.push(mv-verdi(dag.barnetillegg, endret, kroner))
    }
    celler.push(mv-verdi(dag.prosent, endret, p => str(p) + " %"))
    celler
}

#let meldekortvedtakTabell(meldeperiode) = {
    let harBarnetillegg = meldeperiode.harBarnetillegg
    let columns = (auto, 1fr, auto)
    let align = (left, left, right)
    let header = ([Dato], [Status], [Tiltakspenger])
    if harBarnetillegg {
        columns.push(auto)
        align.push(right)
        header.push([Barnetillegg])
    }
    columns.push(auto)
    align.push(right)
    header.push([Andel av sats])

    letter-table(
        språkinnstillinger-nb,
        column-align: align,
        columns: columns,
        ..header,
        ..meldeperiode.dager.map(dag => mv-dag-celler(dag, meldeperiode.korrigering, harBarnetillegg)).flatten(),
    )
}

#let meldekortvedtakSum(meldeperiode) = if meldeperiode.korrigering [
    #brødtekst[Til sammen for perioden: *#kroner(meldeperiode.beløp) kroner*. Før endringen var beløpet #kroner(meldeperiode.beløp - meldeperiode.beløpDiff) kroner.]
] else [
    #brødtekst[Til sammen for perioden: *#kroner(meldeperiode.beløp) kroner*.]
]
