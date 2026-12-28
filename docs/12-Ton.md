# 12. Ton

## Musik und Stimme: ElevenLabs

| Datei | Wo |
|---|---|
| Musik Lange Nacht | An der Küste |
| Musik Brandung | Endgegner der Küste |
| Musik Fluss | Am Calasír |
| Musik Furt | Der Knochenbeißer und Skarg |
| Musik Neunstamm | Torviertel und Lager |
| Musik Urgash | Bresche, der Torbrecher und Urgash |
| Musik Lornoron | Im Berg und in Taurosto |
| Musik Kettendrache | Der Hüter des Horts und der Drache |
| Musik Nachtwache | Titel, Wahl, nach dem Sieg |
| Musik Tiefe Hallen | In den Hallen |
| Musik Webmutter | Endgegner |
| Stimme Vorwort | Heldenwahl |
| Stimme Tiefe | Erste Halle |
| Stimme Mutter | Beginn des Endkampfs |
| Stimme Sieg, Stimme Tod | Nach Sieg und Tod |
| Stimmen Anfang, Strand, Klippen, Gesicht, Alte, Mond, Schwur, Zeit | Erzählung von Akt I und der Weg ins Jahr 3000 |
| Stimmen Ufer, Beisser, Jaeger, Furt, Skarg, Speer, Zeit2 | Erzählung von Akt II. Zeit2 ist abgelöst und wird nicht mehr gespielt |
| Stimmen Flusstor, Bresche, Troll, Verkeilt, Seetor, Urgash, Narion, Zeit3 | Erzählung von Akt III und der Weg ins Jahr 3000 |
| Stimmen Stollen, Hueter, Hort, Taurosto, Ketten, Blutbanner | Erzählung von Akt IV |
| Musik Messer | In den Gassen von Hísilondë |
| Musik Blutnacht | Endkampf am Seetor |
| Musik Hof | Am Hof der Vierzehn |
| Musik Vetter | Duell mit Lómacil |
| Stimmen Zeit4, Blutnacht, Trauernde1 und 2, Brief1 und 2, Sercandur, Seetor2 und 3 | Der Weg zu Akt V und die Blutnacht |
| Stimmen Hof, Sohn1, Fackel1 bis 3, Vetter, Vetter2 und 3 | Der Hof der Vierzehn |
| Stimmen Nachhall1 bis 3 | Was aus den Entscheidungen von Akt V wurde |
| Musik Mornosto, Musik Zweiundvierzig | Die brennende Feste und ihr Endkampf |
| Musik Stollenkrieg, Musik Schlundpforte | Der Krieg im Dunkeln und der Kampf gegen Morcáno |
| Stimmen Zeit5, Mornosto, Mornosto2, Zweiundvierzig, Name1 und 2, Knechte1 und 2, Liste1 und 2 | Mornosto |
| Stimmen Zeit6, Schlund, Schlund2, Neunzehn1 bis 3, Angebot1 und 2, Morcano, Mauer1 und 2 | Die Stollen und die Schlundpforte |
| Stimmen Nachhall4 und 5 | Der letzte Stein, erzählt im Jahr 3000 |
| Musik Tempel, Musik Große Flamme | Der Tempel in Nandemar und sein Endkampf |
| Musik Fron, Musik Zählmeister | Der untere Grund und die Zählhalle |
| Stimmen Zeit7, Tempel, Tempel2, Glutwahrer, Schürer1 und 2, Rat1 und 2, Flamme1 und 2 | Der Tempel |
| Stimmen Zeit8, Fron, Fron2, Zählmeister, Hand1 und 2, Stelle1 und 2, Seite1 und 2 | Der untere Grund |
| Stimmen Zeit9, Nachhall6 bis 8 | Der Weg ins Jahr 3000. Zeit9 hat Zeit3 abgelöst |
| Musik Nandemar, Musik Löscherin | Akt IX: die Nacht der tausend Feuer und ihr Endkampf |
| Musik Spiegel, Musik Spiegelkönigin | Akt IX: die Spiegelhöhle und ihr Endkampf |
| Musik Ungwemar, Musik Amme | Akt IX: die Stadt im Netz und ihr Endkampf, ein Wiegenlied |
| Stimmen Zeit10, Nandemar, Loescherin, Nandemar2 | Akt IX, Nandemar |
| Stimmen Wissen1 und 2, Klopfen1 und 2, Morgen1 und 2 | Akt IX, Begegnungen in Nandemar |
| Stimmen Zeit11, Spiegel, Spiegelkoenigin, Spiegel2 | Akt IX, Spiegelhöhle |
| Stimmen Banner1 bis 5 | Akt IX, Begegnungen in der Spiegelhöhle |
| Stimmen Haft, Pforte, Morniel1 bis 3 | Akt IX, Vorspann der Schattenweberin und Zwischenspiel an der Pforte |
| Stimmen Ungwemar, Amme, Ungwemar2 | Akt IX, Ungwemar |
| Stimmen Achte1 bis 5, Wappentür, Wappentür2, Schwester, Rat3058 | Akt IX, Begegnungen in Ungwemar |

Prompts, Einstellungen und Kosten stehen in `Assets/Nachtjahre/Ton/QUELLEN.txt`. Die Musik ist auf Schleifen von 96 bis 116 Sekunden geschnitten, das Ende läuft in den Anfang über.

**Noch offen:** Kein Mensch hat die Aufnahmen bisher angehört. Bitte besonders auf die Aussprache von Tinwëril, Tirissë, Nólwen, Miam, Morcáno, Tirmindon, Lókendil, Lómacil, Hísilondë, Ambarwen, Ruinel, Úvanwë, Laurissë, Hrívaron und Morniel achten.

## Geräusche: ElevenLabs

280 Dateien in 138 Gruppen, erzeugt mit ElevenLabs. Das öffentliche Teilen im Konto ist ausgeschaltet. Je Klang gibt es bis zu vier Fassungen, das Spiel wechselt sie ab.

Die Originale liegen in `~/Projekte/Audio-Nachtjahre`. Dieses Skript holt sie ins Spiel, kürzt Stille am Anfang, blendet Knackser weg und schneidet die Musikschleifen:

```
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 Werkzeuge/klang_einbau.py
```

Blenders Python, weil dort numpy dabei ist. Mit dem Zusatz `musik` werden auch vorhandene Schleifen neu geschnitten. `Werkzeuge/klang.py` rechnet die alten Ersatzklänge und **überschreibt dabei die Aufnahmen**. Danach also immer `klang_einbau.py` laufen lassen.

`Aufflammen` kam ohne Anschwellen aus dem Rechner und `Musik Tempel` wurde stetig lauter. Beides gleicht `klang_einbau.py` aus (`ANLAUF`, `EBNEN`).

## Akt V: Texte und Absicht

Erzeugt am 26.12.2026, noch von niemandem angehört. Die Spalte Stimmung ist die Absicht. Sie wurde ElevenLabs nicht mitgegeben, beim Anhören also damit vergleichen. Texte wörtlich aus `daten_akt5.py` und `Akt5.cs`. Fehlt eine Aufnahme, spielt `Spiel.Klangname` verwandte Musik. Damit das Spiel die neuen Dateien findet, muss der Bestand im Unity-Editor einmal neu gebaut werden (`HallenBauer.Alles`).

| Kennung | Text | Stimmung |
|---|---|---|
| `Stimme Zeit4` | Tausend Jahre Krieg. Um das Jahr 800 tötet zum ersten Mal ein Elb in Miam einen anderen. Dann findet einer aus dem Haus Valunas ein sterbendes Drachenkind und lässt es leben. Sie nennen ihn Lókendil, den Drachenfreund. Er bringt den Frieden, und zehnmal hat man versucht, ihn dafür zu töten. | Wie Zeit3: ruhig, weit weg, eine lange Zeit in einem Atem |
| `Stimme Blutnacht` | Neumond. In den Gassen von Hísilondë ist jede Laterne gelöscht, und das Banner, das sie vor vierhundert Jahren verbrannt haben, weht über dem Hafen. Ambarwen hält das Seetor. Entzünde die Laternen. Wer noch in den Gassen ist, muss wissen, wohin. | Leise, gespannt, fast geflüstert |
| `Stimme Trauernde1` | Sie pfeift, zweimal lang, einmal kurz. Auf den Dächern wird es still. Dann geht sie, und niemand hält sie auf. Du hast nicht gefragt, wie ihr Kind hieß. | Sanft, am Ende nachdenklich |
| `Stimme Trauernde2` | Zwei von der Seetorwache nehmen sie mit. Sie nicken dir zu. Am Seetor werden sie neben dir stehen. Die Trauernde sieht zurück, aber nicht zu dir. | Nüchtern, etwas zu knapp |
| `Stimme Brief1` | Ambarwen liest ihn zweimal. Dann verbrennt sie ihn nicht, sie faltet ihn. Von diesem Tag an steht vor jeder Tür des Hauses Valunas eine Wache, die nicht aus dem Haus Valunas ist. | Sachlich, wachsam |
| `Stimme Brief2` | Du steckst ihn ein. Vielleicht irrst du dich. Vielleicht wartet jemand sein Leben lang darauf, dass du dich nicht irrst. | Leise, zu sich selbst |
| `Stimme Sercandur` | Ambarwen hält das Tor nach vorn. Niemand hat daran gedacht, es nach hinten zu halten. Er trägt das Blutbanner, und er ist ein Elb wie du. | Schwer, ohne Hass |
| `Stimme Seetor2` | Draußen auf der Felszunge ruft Ruinel einen Drachen beim Namen, und der ganze Himmel hört es. Jetzt weiß jeder, wer mit wem im Bund war. Elben haben in dieser Nacht Elben getötet. Es ist das zweite Mal. | Fest, dann erschüttert |
| `Stimme Seetor3` | Sie führen Sercandur ab, und er geht aufrecht. Draußen auf der Felszunge ruft Ruinel einen Drachen beim Namen, und der ganze Himmel hört es. Elben haben in dieser Nacht Elben getötet. Es ist das zweite Mal. Aber nicht an diesem Tor. | Fest, am Ende ein wenig Wärme |
| `Stimme Hof` | Vierzehn Häuser, vierzehn Stimmen, und jede hat ihren Preis. In zwei Jahren soll Lókendil eine Krone tragen. Heute Nacht sind die Feuer im Hof ausgegangen, alle auf einmal. Das tun Feuer nicht. | Kühl, trocken, misstrauisch |
| `Stimme Sohn1` | Er sagt es dir. Du sprichst es ihm nach, damit er hört, dass du es behalten hast. Er lässt das Messer stecken. „Der Vetter hört auf Namen“, sagt er im Gehen. „Falls du mit ihm reden musst.“ | Sehr leise |
| `Stimme Fackel1` | Zwei von der Passwache nehmen die Fackel, ohne ein Wort. In der Halle der Kiele werden sie neben dir stehen. Einer von ihnen fragt leise, wo der Vetter heute Nacht ist. | Ruhig, ein leiser Zweifel am Ende |
| `Stimme Fackel2` | Úvanwë schickt eine Heilerin. Sie trägt die Fackel, als wäre sie ein krankes Kind. „Wir kämpfen nicht für dich“, sagt sie. „Wir stehen nur da, wo du sonst fallen würdest.“ | Warm, bestimmt |
| `Stimme Fackel3` | Laurissë zahlt sofort und in Glut. Ein Diener zählt sie dir vor. Du siehst, wie er danach auch einem anderen etwas gibt, und der trägt eine Klinge unter dem Mantel. | Trocken, fast spöttisch |
| `Stimme Vetter` | Über dem Dach schreit Ruinel, und im selben Augenblick ist Lókendil wach. Das Messer trifft nur das Kissen. Der es geführt hat, steht jetzt unter dem Schwanenbug. Er heißt Lómacil, und er ist ein Valunas. | Atemlos beginnend, dann still |
| `Stimme Vetter2` | Lókendil lässt seinen Vetter nicht töten. Er lässt ihn gehen, und er bittet uns, den Namen nicht mehr zu sagen. Im Osten steht ein Tor offen für jeden, den Miam nicht mehr will. | Müde, gefasst |
| `Stimme Vetter3` | Als die Wache kommt, ist der Platz unter dem Schwanenbug leer. Der Rat verbannt einen, der schon gegangen ist. Lókendil fragt dich nicht. Er sieht dich nur lange an und bittet uns dann, den Namen nicht mehr zu sagen. | Leise, ohne Urteil |
| `Stimme Nachhall1` | Zwei Jahre später trägt Lókendil eine Krone aus Kettengliedern. Irgendwo im Osten lebt einer, der sein Messer weggelegt hat, weil du ihn darum gebeten hast. Er wird es wieder aufheben. Aber nicht in dieser Nacht. | Warm, traurig |
| `Stimme Nachhall2` | Zwei Jahre später trägt Lókendil eine Krone aus Kettengliedern. Im Gedenken der Tausend Jahre verliest er selbst die Namen der Toten. Bei einigen davon siehst du auf deine Hände. | Schwer, langsam |
| `Stimme Nachhall3` | Zwei Jahre später trägt Lókendil eine Krone aus Kettengliedern. Lómacil geht nach Osten, dorthin, wo Morcáno eine dunkle Feste baut. Man sagt den Namen nicht mehr. Deshalb fragt auch niemand, was aus ihm wird. | Kühl, ein leiser Vorwurf |

| Kennung | Datei | Was es sein soll |
|---|---|---|
| `Musik Messer` | `musik_messer` | Gassen bei Neumond. Tiefe Streicher, gezupfte Saiten wie Schritte auf Dächern, lange Pausen. Schleife, etwa 110 s, kein Gesang |
| `Musik Blutnacht` | `musik_blutnacht` | Endkampf am Seetor. Trommeln, eine einzelne Fidel, die sich nicht unterkriegen lässt, schneller Puls |
| `Musik Hof` | `musik_hof` | Leerer Saal, Harfe und Glasklang, höflich und falsch, darunter ein Ton, der nicht weggeht |
| `Musik Vetter` | `musik_vetter` | Duell. Dreiertakt wie ein Tanz, Streicher, Klingen im Rhythmus, in der Mitte fast Stille |
| `Blutnacht` | `Blutnacht` | Umgebung, Schleife: ferne Rufe, Glocke vom Hafen, Feuer weit weg, einmal ein Flügelschlag |
| `Hofnacht` | `Hofnacht` | Umgebung, Schleife: Saal bei Nacht, Kerzen, Wind an hohen Fenstern, Schritte im Stockwerk darüber |
| `Schleier` | `Schleier_1` bis `_3` | Jemand vergeht im Rauch: weicher Stoffschlag, kurzer Atem, unter 0,6 s |

## Regeln im Spiel

- Höchstens 28 Klänge zugleich, jeder leicht anders in der Tonhöhe.
- Die Musik wird leiser, wenn die Stimme spricht.
- Musik, Klänge und Stimme sind getrennt regelbar.

## Akt VI: Texte

Erzeugt am 27.12.2026, noch von niemandem angehört. Texte wörtlich aus `daten_akt6.py`, `Akt6.cs` und `Stillenherr.cs`.

| Kennung | Text |
|---|---|
| `Stimme Zeit5` | Lókendil legt die Krone ab, und Ambarwen setzt sie auf. Sie vergisst nichts. Eines Morgens liegt eine Liste auf ihrem Thron, einundvierzig Namen aus sechs Häusern. Sie liest sie alle vor, in der Halle der Kiele, bei geschlossenen Türen. Wer fliehen kann, flieht nach Osten. Dort hat Morcáno gewartet. |
| `Stimme Mornosto` | Mornosto, die Dunkelfeste. Zwölf Jahre Krieg, und heute Nacht soll er enden. Maltaruin fliegt voraus, und ihr Feuer fragt nicht, wer darunter steht. Entzünde die Signalfeuer. Wo eines brennt, dreht sie ab. |
| `Stimme Zweiundvierzig` | Vor fünf Jahren hat jemand von innen ein Flusstor geöffnet, und zweihundert sind in dieser Nacht gestorben. Auf der Liste standen einundvierzig Namen. Er ist der zweiundvierzigste. |
| `Stimme Mornosto2` | Dreimal fliegt Maltaruin über die Feste. Beim dritten Mal brennt nichts mehr, was brennen kann. Wer noch lebt, ist unter den Berg gegangen, in die Gänge, die Morcános Knechte seit Langem graben. |
| `Stimme Name1` | Du siehst zur anderen Seite, so lange, wie einer mit einer Wunde braucht. Er geht nicht nach Westen. Er geht hinunter, dorthin, wo die anderen sind. |
| `Stimme Name2` | Zwei Wachen nehmen ihn mit. Ambarwen fragt ihn nach den dreien, die er kennt, und er nennt sie. Danach schickt sie auch ihn nach Osten, zu denen, die er verraten hat. |
| `Stimme Knechte1` | Die Kette fällt, und es klingt wie eine Glocke. Vierzig laufen los, und jeder trägt jemanden. „Unter dem Berg kennen wir jeden Balken“, sagt die Frau. „Falls du einmal dorthin musst.“ |
| `Stimme Knechte2` | Sie nickt, als hätte sie nichts anderes erwartet. Als du später zurücksiehst, ist die Kette leer und die Mauer schwarz. Vielleicht hat ein anderer den Schlüssel gefunden. |
| `Stimme Liste1` | Ambarwen liest drei Namen, so ruhig wie die einundvierzig davor. Am Morgen sind zwei Stühle leer. Auf dem dritten sitzt jemand, der dich von nun an sehr genau ansieht. |
| `Stimme Liste2` | Das Papier brennt schnell. Er sieht zu, bis nichts mehr übrig ist. Drei Stühle an Ambarwens Tisch bleiben besetzt. Du wirst nie wissen, welche. |
| `Stimme Zeit6` | Acht Jahre dauert der Krieg unter dem Berg. Drachen passen nicht in die Gänge. Dort unten gibt es keine Farben und keine Häuser, nur Schritte. Elben töten Elben, und niemand sieht, wen. |
| `Stimme Schlund` | Ambarwen will ihnen das Leben lassen, wenn sie heraufkommen. Aber den Weg herauf findet keiner mehr. Zünde die Lampen an. Wer umkehren will, muss sehen können, wohin. |
| `Stimme Neunzehn1` | Zwölf gehen an dir vorbei, einer hinter dem anderen, jeder mit der Hand auf der Schulter des Nächsten. Keiner sagt seinen Namen. Oben wird man sie danach fragen. |
| `Stimme Neunzehn2` | Er dreht sich zu den anderen um und sagt etwas Leises. Dann nimmt er die Lampe und geht vor dir her. Elf Paar Schritte entfernen sich, nach unten. |
| `Stimme Neunzehn3` | Er lacht, und dann merkt er, dass du es ernst meinst. Er gibt dir das Messer. Oben fragt ihn die Wache nach seinem Namen, und er muss lange nachdenken. |
| `Stimme Angebot1` | Sie sieht dich lange an. Dann spricht sie es in den Stollen hinein, und der Stollen trägt es weiter, Gang um Gang. Nach einer Weile hörst du, wie unten jemand etwas fallen lässt, das aus Eisen ist. |
| `Stimme Angebot2` | „Gut“, sagt sie, und es klingt nicht gut. Sie lässt dir zwei Wachen da und eine Rüstung, die jemandem gehört hat. Das Angebot geht hinunter, so kurz, wie es ist. |
| `Stimme Morcano` | Am Ende der Stollen fällt der Berg ins Nichts. Sie steigen hinab, einer hinter dem anderen, und keiner sieht sich um. Morcáno steht davor und hält das Banner, bis der Letzte durch ist. |
| `Stimme Schlund2` | Kein Haupt über uns, sagt Morcáno. Dann geht er als Letzter hinab, und niemand folgt ihm. Haus Ondion mauert die Zugänge zu, und Ambarúr brennt sein Siegel in den Stein. Wir haben dort unten schon einmal etwas eingeschlossen, sagt der Drache. Niemand fragt, was. |
| `Stimme Mauer1` | Der Stein passt genau. Das Klopfen wird leiser, und dann ist es nur noch in deinem Kopf. |
| `Stimme Mauer2` | Der Maurer sieht auf deine Hand und dann auf dich. Er sagt nichts. In der Nacht legt jemand Brot vor den Spalt. |
| `Stimme Nachhall4` | Achthundert Jahre hält die Mauer. Einmal im Jahr legt jemand aus dem Haus Ondion das Ohr daran und schreibt auf, was er hört. Es steht immer dasselbe Wort da: nichts. Im letzten Buch ist die Schrift zittrig. |
| `Stimme Nachhall5` | Fünfzig Jahre lang lag Brot vor dem Spalt, den du offen gelassen hast, und am Morgen war es fort. Dann hat ihn jemand zugemauert. Von innen. |

## Akt VII: Texte

Erzeugt am 27.12.2026, noch von niemandem angehört. Texte wörtlich aus `daten_akt7.py`, `Akt7.cs` und `Glutherr.cs`. Ein Spracherkenner hat sie gegengelesen. Zwei Stellen bitte zuerst anhören: In `Stimme Tempel` klingt „Nandemar“ für ihn wie „Nandedemar“, in `Stimme Stelle2` hört er „gibt ihr“ statt „gibt dir“.

| Kennung | Text |
|---|---|
| `Stimme Tempel` | Nandemar, am Abend vor dem Fest. Das Feuer im Tempel ist seit Jahrhunderten nicht ausgegangen. Unter dem Boden schaufelt jemand Kohle. Entzünde die Herde. Dort darf sich jeder wärmen, auch die von unten. |
| `Stimme Glutwahrer` | Als Nandemar im ersten Kriegsjahr brannte, stand er im Brunnen, bis zum Hals im Wasser. Seitdem hütet er das Feuer. Er glaubt, was man anbetet, kommt nicht zurück. |
| `Stimme Tempel2` | Im Rat verlangen die Glutwahrer, dass nur noch zu den Drachen gebetet wird. Sechs Häuser sind dafür, acht dagegen. Von denen unter dem Boden spricht keiner der vierzehn. Du hast mitgezählt. |
| `Stimme Fron` | Unter Hísilondë wird wieder gegraben. Sklaven gibt es seit zwölfhundert Jahren nicht mehr, so steht es im Gesetz. Die hier heißen Diener. Löse ihre Ketten, und zünde Lichter an vor den Händen an der Wand. |
| `Stimme Zählmeister` | Er hat nie eine Peitsche gehalten. Er schreibt auf, welches Haus wie viele schickt, und zieht unter jede Seite einen sauberen Strich. Fremde stehen nicht auf seiner Liste. Auch dein Haus steht dabei. |
| `Stimme Fron2` | Tinwëril liest die Liste im Stehen. Am Abend heißt keiner mehr Diener. Sie gehen heim in ihre Gruben. Im selben Jahr findet ein Kundschafter einen Riss in einem Siegel. Er kommt von innen. |
| `Stimme Zeit7` | Die Siegel halten. Die Drachen lehren uns Recht, Feuer und Geduld, und sie verlangen nichts dafür. Erst danken wir ihnen. Dann verneigen wir uns. Nach vierhundert Jahren weiß keiner mehr, wann wir angefangen haben zu knien. |
| `Stimme Zeit8` | Königin Tinwëril baut Hallen der Lehre, und jedes Haus schickt seine Kinder. In den Goblingruben weben Spinnen, die dort nicht hingehören. Die Zwerge räumen ihre tiefsten Stollen und sagen nicht, warum. Wir beten. |
| `Stimme Zeit9` | Hundertfünfzig Jahre lang steht der untere Grund leer. Einer der Drachen ruft die anderen zusammen, und uns sagt niemand, worüber sie reden. Der Rat lagert Wein in den Hallen. Dann kommt eine Nacht ohne Mond. |
| `Stimme Nachhall6` | In deinem Haus hat man die Seite gerahmt und in einen Flur gehängt, in den nie jemand geht. Du gehst manchmal hin. |
| `Stimme Nachhall7` | Die Seite trägst du immer noch bei dir. Sie ist an den Falten durchsichtig geworden. Die Zahl kann man noch lesen. |
| `Stimme Nachhall8` | In Nandemar brennt am Tor noch immer das kleine Feuer. Keiner weiß mehr, wer es angezündet hat. Es ist das letzte, das in dieser Nacht ausgeht. |
| `Stimme Schürer1` | Sie gehen mitten durch die Betenden, schwarz bis zu den Augen. Der Gesang bricht ab. Eine Frau hebt ihr Kind hoch, damit es etwas sieht, und lässt es dann wieder herunter. |
| `Stimme Schürer2` | Keiner merkt, dass sie fort sind. Erst am Morgen fragt jemand, warum es im Tempel so kühl ist. „Unter Hísilondë sind noch welche“, sagt die Frau. „Ich sage ihnen, dass du kommst.“ |
| `Stimme Rat1` | Du redest nicht lange. Nólwens Schreiber setzt an, deinen Namen aufzuschreiben, und lässt es dann. In der Chronik steht später: Jemand sprach dagegen. |
| `Stimme Rat2` | „Mir auch nicht“, sagt Almaron. Er lässt dir seine Decke da und etwas, das ein Kranker ihm geschenkt hat. Dann geht er allein. |
| `Stimme Hand1` | Der Ruß ist noch weich, nach all der Zeit. Deine Hand ist die einzige in deiner Größe. Die Alte betrachtet sie lange. „Na gut“, sagt sie. |
| `Stimme Hand2` | Du stellst das Licht so, dass es auf alle fällt. Sie nickt. „Das ist mehr, als die meisten machen.“ Aus einer Ritze gibt sie dir, was jemand vor langer Zeit dort versteckt hat. |
| `Stimme Stelle1` | Er sieht die Reihe, die Pflöcke, die Knöchel. Er sagt nichts. Dann geht er zu den Klingen am Tor und redet leise mit ihnen. Als er zurückkommt, sind es weniger. |
| `Stimme Stelle2` | Er gibt dir seine neue Rüstung, weil er sie nicht mehr anziehen will. Zu Hause wird man ihn fragen, warum er gekündigt hat. Er übt den Satz schon auf der Treppe. |
| `Stimme Seite1` | Du liest vor dem ganzen Rat, und du fängst mit deinem Haus an. Danach muss keiner mehr so tun, als ginge es um die anderen. Zu Hause ist an diesem Abend dein Stuhl der einzige leere. |
| `Stimme Seite2` | Dreizehn Häuser stehen im Buch, und in der Mitte ist ein Rand aus Papierfetzen. Tinwëril fährt mit dem Finger darüber. Sie fragt nicht, welche Seite fehlt. Sie kann bis vierzehn zählen. |
| `Stimme Flamme1` | Du legst die Glut in die Schale am Tor. Sie reicht für zwei Hände. Er hält seine darüber, und eine Schürerin ihre daneben. Am Morgen legt jeder ein Scheit nach, der vorbeikommt. |
| `Stimme Flamme2` | Ihr sitzt im Dunkeln, bis es hell wird. Kein Drache kommt. Gegen Morgen schläft er ein, zum ersten Mal ohne Wache. Am nächsten Abend zünden sie die Flamme wieder an. Sie ist kleiner. |

## Akt IX: Texte und Klänge

Erzeugt am 27.12.2026, noch von niemandem angehört. Die Gebietstexte stehen wörtlich in `daten_akt9.py`, Zeit10 und Zeit11 stammen aus dem Entwurf. Die kurzen Sätze der Begegnungen kamen am 28.12.2026 dazu und stehen weiter unten.

Fünf Aufnahmen hatte der Spracherkenner falsch verstanden. Am 28.12.2026 gab es dafür neue Versuche mit anderer Schreibweise für den Sprecher. Der Text im Spiel ist gleich geblieben.

| Kennung | Stelle | Jetzt |
|---|---|---|
| `Stimme Ungwemar2` | Niemand jubelt | Neu, richtig verstanden |
| `Stimme Spiegel` | die Höhle singt zurück | Neu, richtig verstanden |
| `Stimme Ungwemar` | Morniel hat dir; sieh hin | Neu, aus zwei Aufnahmen am Satzende geschnitten. Der Erkenner hört weiter „Moniel hat ihr“ und einmal „sie“ statt „sieh“ |
| `Stimme Loescherin` | von Schrein zu Schrein | Alte Aufnahme behalten. Der Erkenner hört in allen Versuchen „schreien“ |
| `Stimme Nandemar` | Hrívaron | Alte Aufnahme behalten, gehört wird „Rivaron“. Mit deutlichem H wurde daraus „Harevaron“ oder „Herrievaron“ |

Gegenprobe: Auch bei der Stimme Anna von macOS hört der Erkenner „schreien zu schreien“ und „sie hin“. An diesen beiden Stellen sagt er also nichts über die Aufnahme. Hier hilft nur Anhören, ebenso an der Schnittstelle in `Stimme Ungwemar` nach dem ersten Satz.

| Kennung | Text |
|---|---|
| `Stimme Zeit10` | Die Königin ist tot, und ihr Sohn trägt die Krone, ohne dass ihn jemand gefragt hat. Am Tag bestellen wir die Felder. Am Abend nageln wir die Türen zu. Viele beten noch zu den Drachen. Immer mehr fragen sie etwas. |
| `Stimme Nandemar` | Zwölf Jahre lang gehört uns der Tag und ihnen die Nacht. König Hrívaron lässt tausend Holzstöße um das Dorf schichten und die Tore unbewacht. Es soll aussehen, als hätten wir aufgegeben. Halte drei Feuer am Leben, bis der Ring brennt. |
| `Stimme Loescherin` | In der ersten Nacht ging sie von Schrein zu Schrein und nahm sich für jeden Zeit. Sie hat nichts zerstört. Sie hat zugedeckt, wie man ein Kind zudeckt. |
| `Stimme Nandemar2` | Die Drachen fliegen über das Feuer, und die Nacht wird zum Tag. Tausende kommen nicht mehr nach Hause. Wir haben gesungen. Erst am Morgen haben wir gesehen, wie jung sie waren. |
| `Stimme Zeit11` | Woher wussten sie, wo die Drachen schlafen? Eine Gefangene sagt es, bevor sie stirbt: Der Sturm spricht mit dem Netz. Einer der Drachen hat die eigenen verraten. Sie halten ihn fest. Töten dürfen sie ihn nicht. |
| `Stimme Spiegel` | Die Häuser Nárendur und Sornion gehen voran. Sie haben seit Jahren keine Schlacht verloren. Sie singen im Gehen, und die Höhle singt zurück, einen halben Ton tiefer. |
| `Stimme Spiegelkoenigin` | Sie hat kein eigenes Gesicht. Wer zu ihr kam, brachte immer eines mit. |
| `Stimme Spiegel2` | Der König hört die Zahl und fragt kein zweites Mal. An diesem Abend begreift er, dass wir dort unten nicht siegen werden. Er sagt es niemandem. Er lässt nur keine Lieder mehr schreiben. |
| `Stimme Ungwemar` | Morniel hat dir den Weg aufgezeichnet und an drei Stellen den Stift abgesetzt. Dort wohnt jemand, den sie kennt. Lösche drei Laternen. Und sieh hin, hat sie gesagt. Bitte sieh richtig hin. |
| `Stimme Amme` | Jedes Kind in dieser Stadt kennt ihr Lied. Wer dabei einschläft, gehört dem Netz. Wer wach bleibt, wird am Morgen gefragt, warum. |
| `Stimme Ungwemar2` | Zehn Jahre reden sie noch. Dann bricht ein weiteres Siegel, und der älteste der Drachen sagt, dass er sich geirrt hat. Der Rat stimmt ab. Elf dafür, drei dagegen. Niemand jubelt. |

| Klang | Dateien | Wofür |
|---|---|---|
| `Nandemarnacht`, `Spiegelhoehle`, `Netzstadt` | je 1 | Umgebung der drei Orte, Schleife von 20 s |
| `FeuerSchwach` | 2 | Ein Feuer ist fast aus |
| `FeuerEntfacht` | 3 | Ein Feuer wird wieder entfacht |
| `RingBrennt` | 2 | Der Ring aus Holzstößen springt an. Der Höhepunkt kommt nach 2,2 und 1,1 s |
| `KristallWach` | 2 | Ein Kristall wird wach, schwillt an |
| `KristallBruch` | 3 | Ein Kristall zerbricht |
| `LaterneAus` | 2 | Laterne gelöscht |
| `WacheHorcht` | 2 | Eine Wache wird aufmerksam |
| `Netzglocke` | 2 | Alarmglocke |
| `Spieluhr` | 1 | Spieluhr der Amme, Schleife von 10 s |
| `SpieluhrAus` | 2 | Die Spieluhr wird angehalten |

Für Schritte im Wasser gibt es schon `SchrittWasser`.

### Die Begegnungen

Erzeugt am 28.12.2026, noch von niemandem angehört. Texte wörtlich aus `Akt9.cs`, `NachtSpiegel.cs` und `Zwischenspiel.cs`, die von Ungwemar aus `Akt9Ungwemar.cs` und `NachtUngwemar.cs` im Zweig `ungwemar`. Der Spracherkenner versteht alles richtig bis auf Namen: „Moniel“ in `Stimme Haft`, „Narrendur“ in `Stimme Banner1`.

| Kennung | Text |
|---|---|
| `Stimme Wissen1` | Sie nimmt die Nägel aus dem Mund, einen nach dem anderen. „Dann hole ich die anderen“, sagt sie. Kurz darauf tragen vier Leute Holz durch die Höfe. Keiner von ihnen sieht dich an. |
| `Stimme Wissen2` | Sie bedankt sich, dass du da bist. Dann geht sie hinein. Du hörst, wie sie von innen weiternagelt. |
| `Stimme Klopfen1` | Er setzt sich ans Feuer, obwohl es ihm wehtut. Er hat die Wahrheit gesagt. „Sie klopfen anders als ich“, sagt er. „Zu langsam. Hör darauf.“ |
| `Stimme Klopfen2` | Du sagst nichts. Er wartet eine Weile. Dann sagt er, dass er es verstehen kann, und geht. Er hat die Wahrheit gesagt. Das erfährst du erst am Morgen. |
| `Stimme Morgen1` | Die Frau von gestern Abend zieht die Nägel aus der Tür. Sie sieht den Ring an, dann die offenen Tore, dann dich. Sie sagt nichts. Sie weiß es. |
| `Stimme Morgen2` | Vor der Tür liegt ein kleines Paket mit Brot. Es war für drinnen. |
| `Stimme Banner1` | „Nárendur“, sagt einer und zeigt auf dein Zeichen, als müsste er es den anderen beweisen. „Wir dachten, oben ist keiner mehr von uns. Wir waren ein ganzes Heer. Wir haben so laut gesungen, dass wir nicht gehört haben, wer mitsingt.“ |
| `Stimme Banner2` | „Sornion“, sagt eine, bevor du den Mund aufmachst. Sie kennt das Zeichen. „Dann bist du echt“, sagt sie. „Die anderen, die so aussahen wie wir, haben unser Haus nie richtig ausgesprochen.“ |
| `Stimme Banner3` | Du nimmst ihm die Stange ab, und er lässt sie los, weil er mit den Augen am Tuch hängt. Es ist schwerer, als es aussieht. Er geht hinter ihm her, und damit auch hinter dir. |
| `Stimme Banner4` | Du stellst dich neben ihn und sagst nichts. Eine Weile hört man nur Wasser. Dann hört man etwas anderes. |
| `Stimme Banner5` | Er hat dir die ganze Zeit zugesehen. „Ihr hättet gehen können“, sagt er. Dann nimmt er die Hände von der Stange, erst die eine, dann die andere. Das Banner fällt nicht um. |
| `Stimme Haft` | Man hat dir oben ein Zimmer gegeben, ein Bett und eine Chronik. Lies, hat Morniel gesagt. Du sollst wissen, wen man dich hassen gelehrt hat. |
| `Stimme Pforte` | Seit die Mauer steht, hat die Wache an der Pforte nur den Wind gehört. In dieser Nacht hört sie Schritte, und die kommen von unten. Es ist eine Einzelne. Sie geht so, dass man sie hören muss. |
| `Stimme Morniel1` | „Meine Mutter hat durch deinen Spalt den Himmel gesehen. Eine Handbreit. Sie hat mir nie gesagt, welche Farbe er hatte.“ |
| `Stimme Morniel2` | „Der ist warm“, sagt sie, als wäre es eine Anklage. |
| `Stimme Morniel3` | „Gut“, sagt sie. „Eine von uns sollte aufpassen.“ |
| `Stimme Achte1` | Das hat sie noch niemand gefragt. Sie denkt nach. Sie denkt so lange nach, dass auf der Brücke Schritte zu hören sind. |
| `Stimme Achte2` | Dann nickt sie. „Ja“, sagt sie, sehr deutlich, damit es zählt. |
| `Stimme Achte3` | Du gehst voraus und siehst dich nicht um. Erst hörst du ein Paar Füße hinter dir, dann sind es drei. Sie hat zwei andere geweckt. |
| `Stimme Achte4` | „Da drin ist keins mehr“, sagt sie. „Ich habe alle hinausgebracht, während sie gesungen hat. Sie hat nicht aufgehört.“ |
| `Stimme Achte5` | Vor dem Tor steht ein Mädchen. „Da drin ist keins mehr“, sagt sie. „Ich habe alle hinausgebracht, während sie gesungen hat. Sie hat nicht aufgehört.“ |
| `Stimme Wappentür` | An der Tür hängt das Zeichen deines Hauses. Jemand hat es sauber nachgestickt und eine Spinne darübergesetzt. Drinnen lacht jemand, und du kennst das Lachen aus deiner Familie. |
| `Stimme Wappentür2` | An der Tür hängt das Wappen von Tárion, sauber nachgestickt, mit einer Spinne darüber. Oben sagt man, von denen sei keiner mehr übrig. |
| `Stimme Schwester` | Auf der Brücke steht eine Frau mit weißem Haar. Sie sieht dich kommen, und dann sieht sie lange ins Nichts, bis du vorbei bist. Ihr Bruder hat einmal an deinem Feuer gesessen. |
| `Stimme Rat3058` | Drei Jahre danach gibt jemand Morniel Gift. Sie trinkt aus und bittet um einen zweiten Becher, damit der Rat es versteht. |

Zwei Stellen zeigen je nach Held einen anderen Text und haben dafür getrennte Aufnahmen:

- `Stimme Achte4`, wenn der Held das Mädchen schon kennt, sonst `Stimme Achte5` (mit „Vor dem Tor steht ein Mädchen.“).
- `Stimme Wappentür` für das eigene Haus, sonst `Stimme Wappentür2` (nennt Tárion, das einzige Haus, das dort sonst hängt).

`python3 Werkzeuge/stimmen.py` prüft, ob jeder Name eine Aufnahme hat, ob der Text im Spiel derselbe ist und ob die Länge passt.
