# Orange Refurbished Monitor 3.0

Nieuwe installatie met domein `orange_refurbished_monitor`. Niet-officiële integratie.

## Installatie

Zie README.md voor GitHub en Marketplace. Maak een publieke repository, upload de uitgepakte inhoud op rootniveau en maak release `v3.0.0`. Voer desgewenst vooraf `python3 prepare-repository.py OWNER/orange-refurbished-monitor` uit. Voeg de repo toe via Instellingen > Marketplace > Toevoegen via link. Configureer de integratie en schakel monitoring in. Voeg de YAML-kaart handmatig toe.

Het logo is voorlopig een generiek gamepad-icoon. Het optionele script `bash "Installeer Orange-logo.sh"` kan vóór publicatie een logo ophalen; controleer de gebruiksvoorwaarden.

## Bediening
- Automatisch controleren: aan/uit. Reset wist foutteller en wachttijd, niet de voorraadgeschiedenis.
- Meldingsapparaat en scene zijn apart te kiezen, met aparte aan/uit-schakelaars. Push test stuurt bewust ook een test als automatische push uit staat, mits een apparaat gekozen is.
- Interval 10–600 seconden, bestaande instelling wordt behouden. De werkelijke periode omvat ook netwerk- en verwerkingstijd. Twee aparte overzichtspagina's als beide merken actief zijn.
- Iedere consolevariant heeft een afzonderlijke schakelaar. Alleen de zwarte Xbox Series X 1TB met discdrive wordt herkend (exacte product-URL), niet de Digital Edition.
- Voor iedere nieuwe beschikbaarheid wordt één push met directe productlink en desgewenst één scene-aanroep ingepland. Geen herhaling zolang een product beschikbaar blijft. Als het weer uitverkocht raakt en terugkomt, volgt opnieuw een melding. Bij uitschakelen van een model wordt de voorraadstatus voor dat model gewist; opnieuw inschakelen kan een nieuwe melding geven. Uitschakelen van push of scene annuleert de wachtende acties van dat type; herinschakelen geeft geen retroactieve meldingen. Een al gestarte actie kan nog aflopen.
- Fouten op de Xbox-pagina blokkeren PlayStation niet en omgekeerd. Voorraadgegevens tijdens een storing zijn laatst bekende gegevens; kijk naar de status. Bij volledige uitval groeit de wachttijd tot 5 minuten (of het ingestelde interval indien langer). Bij gedeeltelijke uitval blijft het normale interval gelden.
- Mislukte acties worden lokaal opgeslagen en opnieuw geprobeerd. HA accepteert een push-aanroep, maar dat garandeert geen aflevering door Apple. Scene en push zijn onafhankelijk.
- Een wijziging werkt zonder volledige HA-herstart; bij upgrades kan Home Assistant om een herstart vragen.

## Tests en beperkingen
`python3 test-parser.py` test lokale HTML-fixtures, inclusief digitale Xbox-uitsluiting, meerdere hits, selecties, ontbrekende kaarten en onderhoud. Offline getest met de op 27 november aangeleverde HTML van PlayStation, Xbox, Switch Lite en iPhone 13; niet live getest in jouw HA-instantie. De voorraadindicatie blijft gebaseerd op de uitverkocht-banner; bestelling is niet gegarandeerd. De dashboardkaart gebruikt ingebouwde HA-kaarten, geen extra dashboard-integratie nodig.

## Live-test op afstand 
- Druk op **Test volledige voorraadmonitor** (`button.orange_refurbished_monitor_live_test`). Dit werkt ook als normale monitoring gepauzeerd is.
- Dezelfde HTTP-client en parser halen de Switch Lite-catalogus op. Bij geen positieve voorraad of een fout wordt de iPhone 13-catalogus als reserve geprobeerd. Eén positief product per test.
- Bij positieve voorraad wordt de ingestelde notifyactie aangeroepen met titel LIVE-TEST, productnaam en directe link. De ingestelde scene wordt echt geactiveerd als deze aan staat. Schakel de scene uit als je dat niet wilt. Uitgeschakelde acties worden overgeslagen; de gewone push-test blijft ook werken als automatische push uit staat.
- De test wijzigt geen productievoorraad, wachtrij, normale tellers of modelselectie. Geen automatische test-retries. Een tweede druk tijdens een lopende test wordt genegeerd.
- De statussensor en dashboardkaart tonen tijd, resultaat, product, push- en sceneresultaten. Testresultaten worden niet persistent opgeslagen en resetten bij HA-herstart. Een geslaagde aanroep is geen bewijs dat Apple de push aflevert of lampen fysiek reageren.
- Als beide pagina's geen testvoorraad hebben, is de test onbeslist; er volgt geen fictieve melding. Als een pagina onbereikbaar is en de andere geen voorraad heeft, meldt de test een controlefout.
- De parser controleert ook `outofstock` en `etiquette-oos` als negatieve signalen.
- `python3 test-live-offline.py /pad/naar/html-map` herhaalt de offline regressietest met de vier aangeleverde HTML-bestanden (optioneel; deze snapshots zijn niet meegeleverd).
