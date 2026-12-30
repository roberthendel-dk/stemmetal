---
title: Dokumentation til Stemmetals-værksted
---

# Dokumentation til Stemmetals-værksted

[Åbn Stemmetals-værksted](index.html)

Hele appen er én fil, `index.html`, som åbnes i en browser og virker offline. Intet bliver sendt til en server.

## Sådan bruges den
1. Vælg visning: Søjler, Kurve eller Rangliste.
2. Vælg valgtype. De seneste valgår står klar. Fjern dem, du ikke skal bruge, eller tilføj andre.
3. Skriv navn, parti og stemmetal. Enter går til næste tal.
4. Skriv overskrift og kilde.
5. Vælg "Kopiér embed-kode", eller gem som SVG, PNG, PDF eller HTML. "Gem projekt" gemmer en fil, der kan åbnes igen.

"Vis et eksempel" viser en opdigtet grafik i den valgte visning. Det seneste arbejde bliver gemt i browseren på den computer, du bruger.

## De tre visninger
| Visning | Bedst til |
|---|---|
| Søjler | Én eller få politikere fra valg til valg. Flere får hvert sit felt med samme skala, så de kan sammenlignes |
| Kurve | Udviklingen for to til seks politikere eller partier |
| Rangliste | Mange kandidater ved samme valg, flest stemmer øverst |

Tallene er de samme i alle tre, så du kan skifte frem og tilbage. Akserne begynder altid ved 0. Der er lige langt mellem valgene, også når der er forskel på antallet af år.

## Lodret og vandret
Søjler kan stå begge veje, ligesom i Tidslinje-værksted. Tal og noter bliver stående, når du skifter.

- **Vandret:** valgene står ved siden af hinanden med stående søjler. Bedst til korte noter som "Valgt".
- **Lodret:** valgene står under hinanden som en tidslinje med liggende søjler. Her er der plads til en hel sætning ved hvert valg, op til 160 tegn.

På telefoner bliver den vandrette udgave selv lodret, når der er mere end syv valg, eller når en note er over 24 tegn.

## Grupperede og stablede søjler
Er der mindst to navne, kan du under "Flere politikere" vælge mellem fire måder:

- **Hver for sig:** hver politiker får sit eget felt. Bedst til at vise den enkeltes udvikling, og her er noterne med.
- **Grupperet:** alle politikerne står samlet ved hvert valg. Bedst til at vise, hvem der fik flest hvornår. Farverne forklares øverst.
- **Stablet:** politikerne ligger oven på hinanden, og hele søjlen er summen. Totalen står for enden af søjlen. Brug den kun, når det giver mening at lægge tallene sammen, fx et partis kandidater eller personlige stemmer og listestemmer.
- **Stablet i grupper:** flere stablede søjler side om side ved hvert valg. Dem fra samme parti ligger i samme søjle. Skriv et andet navn i feltet "Søjle" ved en politiker for at bestemme selv, fx "Rød blok". De, der har samme navn i feltet, bliver stablet sammen. Fjern fluebenet ved "Vis søjlernes navne" for at skjule navnene ud for søjlerne. Er der kun én søjle ved hvert valg, vises et automatisk navn ikke.

Fjern fluebenet ved "Vis farveforklaring med navne" for at skjule navnene øverst. Den samlede udvikling står samme sted og forsvinder også. Skriv så i overskriften eller forklaringen, hvad farverne betyder.

Med partiernes farver får politikere fra samme parti hver sin nuance af partifarven.

I stablede søjler tæller "stillede ikke op" som nul. Er et tal ikke oplyst, står der et spørgsmålstegn i stedet for totalen. Er et stykke for lille til sit tal, bliver tallet ikke skrevet, og det står i linjen over grafikken i appen. Ændringen siden valget før vises ikke.

Er der ikke plads til tallene over søjlerne, bliver grafikken selv lodret, fx på telefoner. To til fire politikere er lettest at læse. Noter og partiskift vises ikke i grupperne, og ændringen siden valget før vises kun, når du har valgt lodret. Har to politikere samme partifarve, får den næste en lysere udgave.

## Faner
Flere grafikker kan samles i én, som læseren skifter imellem med faner. Linjen med faner står lige over grafikken og kommer frem, når der er mindst to.

- **Ny fane:** tryk på "+ Tilføj fane" eller + og vælg en tom grafik eller en kopi af den nuværende. En kopi er helt uafhængig af originalen.
- **Skift:** klik på en fane. Panelet til venstre viser altid den aktive fane. Alt bliver gemt, når du skifter.
- **Omdøb:** dobbeltklik på navnet. Fanens navn er uafhængigt af grafikkens overskrift.
- **Flyt:** træk fanen, eller brug ⋯. På telefoner bruges ⋯.
- **⋯ på den aktive fane** kan også vælge, hvilken fane læseren ser først, og skjule, vise, duplikere eller slette den. En skjult fane bliver i projektet, men kommer ikke med ud.

En fane uden tal kommer ikke med ud, før den har fået et tal. Er der kun én fane at vise, er fanelinjen væk, og grafikken ser ud som uden faner.

**Overskrift og forklaring** kan være egen på hver grafik, fælles over alle faner, begge dele eller ingen. Valgene kommer frem, når der er mindst to synlige faner.

**Test embed-kode** viser nøjagtig den kode, som "Kopiér embed-kode" giver som standard. "Vis mobiludgave" har også fanerne med.

**Eksport:** SVG og PNG er altid den aktuelle fane. PDF kan have alle faner som hver sin side, og HTML kan rumme den samlede grafik. I vinduet med embed-koden kan du vælge kun at kopiere den aktuelle fane.

Højden på den indsatte grafik passer til den højeste fane, så intet bliver skåret af. Under lavere grafikker er der derfor lidt luft. Er der mange faner, bliver de brudt over flere linjer. På telefoner er to til fire korte navne lettest at bruge.

"Ny grafik" og "Vis et eksempel" gælder kun den aktive fane. "Åbn projekt" erstatter alle faner. Projektfiler fra før version 2.0 åbnes som én fane, men filer fra 2.0 kan ikke åbnes i ældre versioner.

## Farver
Orange er standard. Du kan også vælge grå, sort, din egen farve, partiernes farver, blå, grøn eller lilla. Farven gælder både søjler, kurver og stregen under overskriften.

- Hver politiker kan få sin egen farve i feltet "Farve" under navnet. Tryk på ⋯ ud for et valg for at farve netop den søjle, fx det seneste valg. "Brug standard" og "Samme som resten" fjerner farven igen.
- Er der flere kurver eller grupperede søjler, får den første den valgte farve. Med orange bliver nummer to grå og nummer tre sort. Derefter følger blå, grøn og lilla, indtil du selv vælger farver ved navnene.
- Med partiernes farver er stregen og dem uden parti orange.
- En meget lys farve kan være svær at se på creme eller hvid bund.

## Tal
- Skriv `1204` eller `1.204`. Procent skrives `12,5`.
- En bindestreg betyder, at personen ikke stillede op.
- Et tomt felt betyder, at tallet ikke er oplyst. Valg uden tal før det første og efter det sidste kommer ikke med.
- Kan et tal ikke læses, bliver feltet rødt, og tallet kommer ikke med. Appen gætter ikke.

## Udvikling og ændring
- **Vis den samlede udvikling** skriver forskellen fra det første til det sidste tal, fx "Fra 412 i 2009 til 1.874 i 2025: +1.462 (+355 %)".
- **Ændring siden valget før** står under årstallet i vandrette søjler og i parentes i lodrette søjler og på ranglisten. Mangler der et tal ved valget lige før, vises ingen ændring.
- Ved procent er ændringen altid i procentpoint.

## Linjen over tallene
Linjen, fx "Personlige stemmer ved kommunalvalg", styres af feltet "Tallene viser". Feltet kan rumme 300 tegn, så der er også plads til hele sætninger. Slet teksten i feltet, så forsvinder den. Fjern fluebenet under feltet, hvis "ved kommunalvalg" ikke skal med. I ranglisten gælder det også årstallet, så skriv det selv i overskriften eller forklaringen. Viser du ændringen siden valget før, kan du sætte flueben ved "Forklar ændringen i linjen over tallene". Så står der også fx "I parentes: ændring siden valget før". Det er slået fra som standard. Skriv så selv i forklaringen, hvad tallene viser, hvis det ikke fremgår af overskriften.

## Navn og bemærkning
Er der kun én politiker, kan navnet over grafikken skjules med fluebenet "Vis navnet over grafikken". Den samlede udvikling har sit eget flueben.

I "Bemærkning nederst" kan du skrive op til 600 tegn, fx et forbehold om en kommunesammenlægning. Teksten står over kilde og kredit og kan sættes i kursiv og med lidt mindre skrift. Hver fane har sin egen bemærkning.

## Noter og partiskift
Tryk på ⋯ ud for et valg. Noten står under søjlen, fx "Valgt" eller "Bliver borgmester", og vises kun i søjler. Har personen skiftet parti, så vælg det gamle parti dér. Partiet står under årstallet, og har du valgt partiernes farver, får søjlen eller kurven det partis farve. I lodrette søjler står partiets fulde navn også.

## Pulserende punkt
Tryk på ⋯ ud for et valg, og sæt flueben ved "Pulserende" for at fremhæve netop det punkt på kurven eller den søjle. En ring breder sig ud som i Kort-værksted og Tidslinje. Tempoet kan være roligt (3 sekunder), normalt (2) eller hurtigt (1,2) og gælder hele grafikken. Pulsen er ren CSS og virker i SVG, HTML og alle embed-koder. PNG og PDF viser grafikken uden puls. Det samme gør CMS'er, der fjerner `<style>`, og læsere, der har slået animationer fra.

## Partier
Forkortelsen står altid efter navnet. Partierne, forkortelserne og farverne er de samme som i Politiske afstemninger. Lokallister tilføjes under "Lokallister og andre partier". Er navnefeltet tomt, bruges partiets navn, så grafikken også kan vise partiernes stemmer. Har to kurver samme farve, bliver den ene stiplet. **Fremhæv** gør de andre grå.

## Indsæt fra tekst
```
Fornavn Efternavn (S)
2017: 812
2021: 1.204, Valgt
2025: 1.874, Borgmester
```

Kolonner fra et regneark virker også, når øverste række er overskrifter: Navn, Parti, 2017, 2021, 2025. Til ranglisten er `Fornavn Efternavn (S): 1.874` nok. Tallet hører så til det valg, der er valgt til ranglisten, ellers det nyeste.

Partiet kan skrives som forkortelse, navn eller listebogstav. Er der fejl i én linje, bliver intet sat ind. Findes navnet i forvejen, bliver tallene føjet til det.

## Find tallene
- [Statistikbanken](https://www.statistikbanken.dk) har tabeller med valgte kandidaters personlige stemmer ved kommunalvalg, fx KV09PERS og KV25PERS. De har kun dem, der blev valgt. Kandidater, der ikke blev valgt, skal findes i kommunens eller KOMBITs valgresultater.
- Personlige stemmer ved folketingsvalget 2026 står i tabellen FV26TOTA.
- Vær opmærksom på, om tallet er personlige stemmer eller stemmer i alt, hvor der også er listestemmer.
- Stemmetal fra forskellige slags valg kan ikke sammenlignes direkte. Ved regionsrådsvalget i 2025 var der fire regioner mod fem i 2021.

## Embed-koder
| Type | Brug |
|---|---|
| Kun den viste grafik, iframe | Standard. Uden scripts. Er pladsen under 600 pixel, vises den smalle udgave |
| Tilpasser sig skærmen | Samme, men som ren HTML og SVG uden iframe. Med faner skal CMS'et også tillade radiofelter og `<style>`. Fjerner CMS'et `<style>`, vises den brede udgave altid |
| Ren SVG | Kræver, at CMS'et tillader SVG |
| Iframe uden mobiludgave | Reserve, hvis standardkoden ikke vises rigtigt |

Med flere faner kan man vælge de to første. Fanerne er lavet med radiofelter og CSS og virker med `sandbox=""`.

## Begrænsninger
Der er plads til 40 navne og 12 valg. PDF bruger standardskriften Helvetica uden at indlejre den.

## Ret i koden
`VERSION`, `KREDIT` og `FONT` står øverst i scriptet, partierne i `PARTIER`, valgtyper og valgår i `VALGTYPER` og målene i `FORM`.

## Test
`python3 tests/test.py` og `python3 tests/faner.py` kræver Python-pakken `playwright` og Chrome.
