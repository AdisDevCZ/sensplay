# SensPlay 0.8.3
## Návod pro testery

> **Verze 0.8.3 je zkušební a v autě zatím neběžela**
>
> - V autě je naposledy vyzkoušená 0.8.2, a to v jednom V60 s jednotkou IHU 3.2 (počítač, který řídí prostřední displej), displejem řidiče 12,3" a kabelem. Běžela asi 35 minut, zčásti za jízdy, bez pádu. S 0.8.0 se CarPlay po kameře pokaždé (dvakrát) vrátil. Co aplikace dělá s bezdrátovým adaptérem a po nastartování, je ověřené jen v emulátoru na počítači. Z jiných aut, s jinými programy CarPlay ani s bezdrátovými adaptéry úplné výsledky nemám. **Couvací kameru i tak vyzkoušej nejdřív ve stoje.**
> - **Začni s motivem Původní.** V ostatních třech do verze 0.8.2 displej ve V60 rušil asi polovinu stisků. S 0.8.3 to má být lepší, v autě ale neběžela.
> - Do verze 0.7.0 se aplikace jmenovala CarPlay TEST.
> - **Poprvé ji zkoušej jen v zaparkovaném autě.** Neinstaluj ji těsně před cestou, na které displej potřebuješ.
> - **Nezapínej Úspornější mapu mezi budíky** (v Pokusech) ani **Širší okolí** mapy. Jsou to nejrizikovější části.
> - **Když se něco pokazí:** odpoj iPhone, aplikaci už neotvírej a odinstaluj ji. Postup je v kapitolách 7 a 8. Píšu tam i to, co z něj sám ověřené nemám. **Displej nejde restartovat ručně**, takže s tím nepočítej.

Díky, že aplikaci zkoušíš. Návod je pro každého, kdo umí zapojit flashku. Přečti si ho celý, než začneš.

> **Než začneš**
>
> - Je to neoficiální zkušební aplikace. Není od Volva ani od Applu.
> - Instalace neoficiálních programů může displej auta poškodit. Instaluješ na vlastní riziko a bez záruky.
> - Za jízdy v aplikaci nic nenastavuj.
> - Mluví česky a anglicky. Jazyk přepneš v Nastavení tlačítkem nahoře, vlevo od tlačítka Pokusy.

## 1. Co aplikace dělá

CarPlay v autě Volvo se Sensusem zabírá jen část prostřední obrazovky. Aplikace ho ukáže větší. Přidá úvodní stránku s hodinami a zkratkami. Na velkém displeji za volantem umí mezi budíky ukázat mapu z iPhonu, hodiny nebo název skladby.

![Úvodní stránka](img/home-en.png "Úvodní stránka. Auto je kresba, model si vybereš v Nastavení.")

Obrázky v návodu jsou z anglické verze aplikace. Rozložení je v češtině stejné.

## 2. Co potřebuješ

- Volvo s jednotkou IHU 3.2, ve kterém už **funguje původní Apple CarPlay od Volva**. Aplikace ho jen zvětší, sama ho nepřidá. Když v autě aktivovaný není, iPhone podle zpráv od jiných lidí neuvidí. Když máš jinou verzi IHU nebo ji neznáš, nejdřív se zeptej v [Issues](../../../issues/new/choose), než něco nainstaluješ. Ověřený návod, kde ji v autě najít, zatím nemám.
- V autě nainstalované **Homebrew**. Je to obchod s neoficiálními aplikacemi pro Sensus.
- iPhone a kabel, i když máš bezdrátový adaptér. Viz rámeček v kapitole 2.
- Flashku ve formátu FAT32. Na počítači ji tak naformátuješ v nabídce Formátovat. **Formátování smaže všechno, co na ní je.**
- Soubor `SensPlay_v0.8.3.vbf` z [Releases](../../../releases). Můžeš si ho i [sestavit](build.md).

### Co čekat ve tvém autě

Na modelu nezáleží. Rozhoduje jednotka, verze programu CarPlay v autě a displej za volantem. **Podrobné výsledky mám jen z jednoho auta, z V60.**

| Výbava | Co čekat | Jak to vím |
|---|---|---|
| IHU 3.2, program CarPlay `4971FD1F`, displej řidiče 12,3" | Všechno, co aplikace nabízí | Vyzkoušeno v jednom V60: 0.8.0 a 0.8.2 zčásti za jízdy, se známými vadami, 0.7.0 a 0.7.2 ve stoje. 0.8.3 zatím ne |
| IHU 3.2, program CarPlay `0F5D5C05` | Velký CarPlay a úvodní stránka. **Mezi budíky nic** (mapa, hodiny ani skladba), ikony navigace, hudby a telefonu zůstanou šedé a aplikace se neotevře po nastartování | Z kódu a emulátoru, ne z auta |
| IHU 3.0, program CarPlay `D9E75D0D` nebo `08B3C81F` | **Zatím prosím neinstaluj.** Několik funkcí by chybělo. **0.8.3 pro ni ověřená vůbec není.** Používá systémovou funkci, kterou starší verze nepoužívaly, a kdyby v IHU 3.0 chyběla, aplikace se neotevře. Jestli máš 3.0 a běží ti tam 0.8.2, nech si její soubor. Návrat na starší verzi ověřený nemám | Z kódu. V takovém autě aplikace neběžela |
| Displej řidiče 8" | Mezi budíky se nejspíš neukáže nic. Prostřední obrazovka by měla fungovat | Odhad, nikdo to nezkoušel |
| Neznámý program CarPlay | Aplikace je udělaná tak, aby nic nezměnila a ukázala číslo programu. Napiš ho do hlášení | Jen emulátor |
| Novější auta s Androidem v prostřední obrazovce | Nepůjde. Aplikace je jen pro Sensus | Je to jiný systém |

- **Zkratky na úvodní stránce:** navigace, hudba a telefon fungují, jen když je zapnuté okno mezi budíky. S displejem 8" nejspíš půjdou taky.
- **Bezdrátový adaptér:** radši použij kabel. Viz rámeček níž.
- **Číslo programu nepoznáš podle modelu ani roku** a předem ho zjišťovat nemusíš. Když ho aplikace nezná, po otevření to napíše a číslo ukáže. Pošli ho do [Issues](../../../issues/new/choose), aplikaci odinstaluj a dál nepokračuj.
- **Jak poznáš 0F5D5C05:** po zapnutí okna mezi budíky stránka napíše, že s verzí CarPlay v tomhle autě mapa zatím nejde. Číslo je i v prvních řádcích záznamu (kapitola 9), za slovem `DiPO.exe`.

> [!CAUTION]
> **Připojuj iPhone kabelem. Když přesto použiješ bezdrátový adaptér, nech vypnuté okno mezi budíky i přibližování dvěma prsty.** Tester s XC90 a IHU 3.2 hlásil, že se mu po spuštění starší verze s adaptérem a se zapnutým oknem restartovala celá jednotka. Příčinu neznám a netvrdím, že ji 0.8.2 nebo 0.8.3 opravuje. Aplikace adaptér předem nepozná, proto jen varuje.
>
> Obojí vypni dřív, než adaptér zapojíš, a zkoušej to jen ve stojícím autě. Bez okna nejde mapa, hodiny ani skladba mezi budíky a ikony navigace, hudby a telefonu zůstanou šedé.
>
> **Poprvé a podruhé se s adaptérem nejspíš otevře původní CarPlay z auta a SensPlay se zavře.** Aplikace to musí dvakrát vidět, než pozná, že v autě adaptér máš. Pokaždé SensPlay znovu otevři, adaptér odpoj a zapoj ho s otevřenou aplikací. Od třetího připojení má CarPlay naskočit v SensPlay. Ověřené je to jen v emulátoru a s některými adaptéry to nemusí pomoct. Po třech připojeních kabelem za sebou aplikace adaptér zase zapomene.

## 3. Instalace

Jsou dvě cesty. U obou nejdřív odinstaluj jinou aplikaci pro velký CarPlay a odpoj iPhone.

**Přes Homebrew, s internetem v autě.** Je to nové a v autě to zatím nikdo nezkoušel.

1. Otevři **Homebrew**, ťukni na **Repositories**, potom na **Add repository** a napiš `AdisDevCZ/sensplay`.
2. Ťukni na **Apps**, otevři **SensPlay** a nainstaluj ho. Když už SensPlay v autě máš, Homebrew nabídne aktualizaci, jen když je moje verze novější.
3. Od té chvíle Homebrew každou novou verzi nabídne tlačítkem **Update**. Může se objevit až po několika minutách. Když jsi instaloval z flashky, k aktualizacím stačí přidat repozitář, nic neodinstalovávej.

**Z flashky**

1. Když už máš v autě jinou aplikaci pro velký CarPlay (CarPlay Full, Lysview a podobné), odinstaluj ji. Dvě takové vedle sebe se ruší.
2. Na flashce vytvoř složku, třeba `carplay`, a soubor `SensPlay_v0.8.3.vbf` do ní zkopíruj. Musí být ve složce, jinak ho může auto samo nabídnout jako svou aktualizaci. Takovou nabídku odmítni.
3. Odpoj iPhone od auta. **Když máš SensPlay 0.7.2 nebo novější**, zavři ho a neodinstalovávej, ať zůstane nastavení. Ve V60 při přechodu z 0.7.2 na 0.8.0 zůstalo. Při přechodu z CarPlay TEST 0.7.0 se nastavení ztratí vždycky, Homebrew bere nové jméno jako jinou aplikaci.
4. Zapoj flashku a na displeji otevři **Homebrew**.
5. Ťukni na **Repositories**, potom na **Install from USB**. Otevři složku a vyber soubor.
6. Počkej, až Homebrew napíše, že je hotovo. Flashku vytáhni.

Aplikaci najdeš mezi ostatními pod názvem **SensPlay**.

## 4. První spuštění

1. Nech iPhone odpojený.
2. Nic restartovat nemusíš.
3. Otevři **SensPlay**. Ukáže se úvodní stránka.
4. Připoj iPhone kabelem.
5. Ťukni na první ikonu dole. CarPlay se otevře přes celou plochu.

Když je CarPlay malý, odpoj iPhone a znovu ho připoj.

## 5. Úvodní stránka

Dole je pět ikon:

| Ikona | Co udělá |
|---|---|
| Kruh se šipkou (>) | Otevře CarPlay. S připojeným iPhonem je zelený. |
| Šipka | Otevře navigaci v iPhonu. |
| Nota | Otevře hudbu. |
| Sluchátko | Otevře telefon. |
| Budík | Když je okno mezi budíky vypnuté, jen otevře stránku Mezi budíky s varováním před bezdrátovým adaptérem. Okno zapneš až tam. Když je zapnuté, každé ťuknutí přepne mezi mapou z iPhonu (čárka pod ikonou) a stálými hodinami (tečka). Mapa se vrátí tak, jak sis ji zvolil(a), tedy i se skladbou. Okno vypneš v Nastavení, Mezi budíky. |

- Navigace, hudba a telefon jsou šedé, dokud nepřipojíš iPhone **a nezapneš okno mezi budíky**. Jeho stránku otevře poslední ikona. Po zapnutí může být potřeba iPhone odpojit a připojit.
- Po připojení iPhonu zůstane úvodní stránka. CarPlay otevřeš první ikonou.
- Ťuknutím na hodiny změníš jejich styl, viz níž.
- Kolečko vpravo nahoře otevře **Nastavení**.
- Z CarPlay se vrátíš ikonou auta v jeho dolní liště. Když tam není, je nahoře malá záložka.
- Tlačítko Domů pod obrazovkou zmenší aplikaci do dlaždice. Ťuknutím na dlaždici ji zase zvětšíš.

### Styl hodin

Ťukni na hodiny na úvodní stránce. Zespodu vyjede nabídka:

| Volba | Možnosti |
|---|---|
| Horní řada | **Všude** mění hodiny na úvodní stránce i mezi budíky. **Jen tady** a **Mezi budíky** mění jen jedny. |
| Písmo | Klasické, Oblé, Patkové, Vysoké, Technické, Široké |
| Tloušťka | Pět stupňů, ťuknutím nebo tažením |
| Velikost | Malá, Střední, Velká |
| Barva hodin | Osm barev |

Hodiny se změní hned. Nabídku zavřeš křížkem. **Vrátit původní vzhled** vrátí oboje hodiny do podoby po instalaci. Ve V60 volba stylu fungovala (0.7.2).

![Styl hodin](img/clock-style-en.png "Nabídka stylu hodin, tady anglicky")

## 6. Nastavení

Po instalaci je zapnuté jen tlačítko z CarPlay zpět do aplikace a navigace je Waze. Všechno ostatní je vypnuté.

| Volba | Co znamená |
|---|---|
| Čeština (nahoře) | Jazyk. Tlačítko střídá Čeština, English a Auto. Auto se řídí jazykem auta, v autě jsem to ještě nezkoušel. |
| Po otevření aplikace spustit CarPlay | Přeskočí úvodní stránku. |
| Po připojení iPhonu spustit CarPlay | CarPlay se otevře hned, jak iPhone připojíš, a taky když aplikaci otevřeš s už připojeným iPhonem. Když na úvodní stránku odejdeš sám, zůstane tam. |
| Tlačítko zpět z CarPlay | Ikona auta v dolní liště CarPlay. |
| Navigace | Waze, Mapy Google nebo Mapy Apple. V autě jsem zkoušel Waze a Mapy Google. |
| Záznam chyb, Uložit | Uloží na flashku záznam o tom, co aplikace dělala. Je jen pro tebe. Nejdřív odpoj iPhone, viz kapitola 9. |
| Motiv a auto | Vzhled aplikace, jeho barva, dojezd na palivo a auto. Viz níž. |
| Přibližování dvěma prsty | Mapu přiblížíš dvěma prsty. Začne platit po novém připojení iPhonu. Mapy Apple k tomu potřebují iOS 26. |

![Nastavení](img/settings-en.png "Nastavení")

### Mezi budíky

Nejdřív to povol v autě: **Nastavení, Moje auto, Displeje, Informace na displeji řidiče, Zobrazit mapu**. Názvy se můžou v tvém autě trochu lišit. V navigaci auta nezadávej trasu, jinak se ukáže její mapa.

| Volba | Možnosti |
|---|---|
| Vypnuto, Zapnuto | Celé okno mezi budíky. Po instalaci je vypnuté. **S bezdrátovým adaptérem ho nech vypnuté.** |
| Bez navigace | Hodiny a datum, Jen hodiny, Skladba, Původní. Po instalaci platí Původní, tedy to, co ukazuje samo auto, bez hodin. |
| S navigací v iPhonu | Mapa, Mapa a skladba, Hodiny. Po instalaci platí Mapa. S volbou Mapa a skladba zůstane mapa v plné šířce a nahoře a dole se o kousek ořízne. |
| Záběr mapy | Blízké okolí, Širší okolí. Projeví se po novém připojení iPhonu. **Nech Blízké okolí**, iPhone pak posílá 30 snímků za vteřinu, za jízdy se jich ale může nakreslit míň. Se širším jich je jen 14 až 15, pokud nezapneš pokus Úspornější mapa mezi budíky. Obojí dohromady v autě ještě nikdo nezkoušel. Ve verzi 0.6.0 s ním mapa za jízdy dokonce zmizela, při první jízdě s 0.8.0 se to nestalo. |
| Pozadí za hodinami | Hory, Žádné |
| Barva hodin a textu | Čtyři barvy. Přednost má barva zvolená ve stylu hodin (kapitola 5). |

![Mezi budíky](img/dials-en.png "Nastavení Mezi budíky")

### Motiv a auto

V Nastavení otevři **Motiv a auto**. Vlevo je malý živý náhled úvodní stránky, vpravo jsou čtyři motivy a pod nimi jejich barvy:

| Motiv | Jaký je | Barvy |
|---|---|---|
| Původní | Vzhled starších verzí, platí po instalaci | Uhel, Denim, Soumrak, Jehličí |
| Dlaždice | Hranaté dlaždice na černé | Oranžová, Denim, Soumrak, Jehličí, Úsvit |
| Klid | Málo obsahu a hodně černé | Denim, Soumrak, Jehličí, Úsvit, Led |
| Krajina | Hory za autem a zkratky v seznamu | Soumrak, Denim, Jehličí, Úsvit, Led |

**Začni s motivem Původní.** Do verze 0.8.2 Dlaždice, Klid a Krajina špatně reagovaly na dotyk. 0.8.3 bere stisk, který displej hned zruší, jako ťuknutí, v autě to ale zatím neběželo.

Motiv mění stránky aplikace a její dlaždici, ne CarPlay ani displej řidiče. Každý motiv si pamatuje naposled zvolenou barvu. Barva zvolená ve stylu hodin má přednost.

**Ukázat u data dojezd na palivo** přidá dojezd, který dává auto, pokud ho dává. Před číslem je malý čerpací stojan. Po instalaci je vypnutý. U plug-in hybridu je to jen dojezd na palivo. V autě nastaveném na míle je jednotka u čísla nejspíš špatně.

![Motiv a auto](img/theme-en.png "Motiv a auto, tady anglicky")

### Vzhled auta

Na stránce Motiv a auto ťukni dole na **Upravit** a vyber svůj model: V60, S60, V90, S90, XC60, XC90 nebo XC40. Změní se kresba na úvodní stránce i v dlaždici. Na ničem jiném to nezáleží, s jiným modelem vyber ten nejpodobnější. **Základní** je obecná kresba, kterou aplikace ukazuje po instalaci.

V motivu Původní mění tlačítko **Pozadí** vlevo nahoře nad autem, co je za ním: Hory, Černá, Studio, Polární záře. Každé ťuknutí ukáže další.

![Vzhled auta](img/look-en.png "Vzhled auta")

Místo kresby můžeš mít **vlastní obrázek**:

1. Připrav obrázek auta šikmo zepředu, přídí doleva, s průhledným pozadím. Ořízni ho těsně kolem auta.
2. Ulož ho jako PNG pod názvem `auto.png`, široký 660 bodů. Větší než 1320 × 580 bodů nebo 1 MB aplikace nevezme.
3. Zkopíruj ho na flashku přímo, ne do složky. Odpoj iPhone a pak zapoj flashku do auta.
4. Na stránce Vzhled auta přepni vpravo nahoře na **Vlastní obrázek** a ťukni na **Načíst z flashky**. Pak ji můžeš vytáhnout.

Dokud platí vlastní obrázek, model se nevolí. Zpátky ke kresbě vede tlačítko **Vrátit původní auto**. Když aplikace při načítání obrázku skončí, příště ho sama vypne a na téhle stránce nabídne **Zkusit znovu**. Použij jen obrázek, na který máš právo. Aplikace ho nikam neposílá.

### Pokusy

Tlačítko **Pokusy** v Nastavení vede na věci, které nejsou hotové. **Nech je tak, jak jsou po instalaci**, dokud tě o ně nepožádám. Nejvíc to platí pro **Úspornější mapu mezi budíky** a **Otevřít aplikaci po nastartování**. **Mapu i s bezdrátovým adaptérem nezapínej vůbec.** **Doplnit chybějící ikonu v nabídce auta** je jen k bodu 34 v seznamu zkoušek.

**Brát i dotyk, který auto hned zruší** na třetí straně je po instalaci jako jediný zapnutý. Je to oprava ztracených ťuknutí. Vypni ho, jen kdyby se něco mačkalo samo, a napiš mi.

**Otevřít aplikaci po nastartování** v 0.8.1 a starších nefungovalo v autě, kde displej aplikaci po startu obnoví sám jako skrytou dlaždici. 0.8.2 to má opravit, vím to ale jen z emulátoru. Jestli chceš pomoct, postup pro zkoušku ve stojícím autě je v bodu 40 seznamu zkoušek.

Nastavení má i skrytou část Pro vývojáře za kódem. Pro běžné používání v ní nic není. Dají se tam uložit kopie programů Volva, takové soubory nikdy nikomu neposílej.

### Pneumatiky

Když auto posílá tlaky, ukážou se po ťuknutí na auto na úvodní stránce. Některá auta je neposílají. Údaje jsem ještě neověřil. Když aplikace ohlásí nízký tlak, změř ho. Když nehlásí nic, neznamená to, že je vše v pořádku. Řiď se varováním auta.

## 7. Když se něco pokazí

Za jízdy nic neřeš. Nejdřív zastav na bezpečném místě. Pak jdi po řadě a přestaň, jakmile je displej v pořádku:

| Krok | Co o něm vím |
|---|---|
| **1. Odpoj iPhone** a flashku. | Ve V60 to vrátilo správnou velikost CarPlay. |
| **2. Displej zamrzl nebo pořád není v pořádku?** Zaparkuj, vystup, zamkni auto a nech ho asi 30 minut stát. Displej pak naběhne znovu sám. | Radí to Volvo pro auta se Sensusem. Po chybě téhle aplikace jsem to nezkoušel. Podržení tlačítka Domů displej nerestartuje, obrazovka jen zhasne na čištění. Aplikace si zvětšení drží jen v paměti, nový start ho má vrátit. |
| **3. Aplikaci už neotvírej a odinstaluj ji** podle kapitoly 8. | V jednom V60 s IHU 3.2 odebrání dřívější verze této aplikace fungovalo. **S verzí 0.8.0 a novějšími jsem ho ještě nezkoušel.** |
| **4. Displej se restartuje pořád dokola?** Nech iPhone odpojený a aplikaci neotvírej. Když displej vydrží zapnutý, hned ji odinstaluj. | Displej může aplikaci po startu obnovit sám jako dlaždici, kterou nevidíš. Vím to z jednoho auta. CarPlay se v ní bez iPhonu neotevře. Když se displej restartuje dokola, aplikaci v autě proto nenechávej. |
| **5. Nepomohlo nic z toho?** Napiš hned do [Issues](../../../issues/new/choose) a nic dalšího neinstaluj. Poslední možnosti jsou tovární nastavení (Nastavení, Systém) a servis Volvo. | Tovární nastavení smaže tvoje osobní údaje. **Nevím, jestli odstraní i aplikaci.** Servis může být placený. |

### Jednotlivé potíže

| Co se děje | Co udělat |
|---|---|
| CarPlay je malý nebo oříznutý | Odpoj iPhone a znovu ho připoj. Když to nepomůže, nech zamčené auto asi 30 minut stát, pak otevři nejdřív aplikaci a teprve potom připoj iPhone. |
| Máš zapojený bezdrátový adaptér a něco nesedí | Zaparkuj, odpoj ho a použij kabel. S adaptérem se v jednom autě restartovala celá jednotka. |
| S adaptérem se otevře původní CarPlay z auta a SensPlay se zavře | Poprvé a podruhé se to čeká, viz rámeček v kapitole 2. Když to trvá dál, použij kabel a napiš mi do [Issues](../../../issues/new/choose) typ adaptéru. |
| Po připojení iPhonu kabelem se otevře původní CarPlay z auta | V jednom autě se to s 0.8.1 stalo. SensPlay otevři znovu. |
| Aplikace se po nastartování neotevře, i když to máš zapnuté | Ťukni na její dlaždici. Po dvou takových startech se vypínač sám vypne a napíše to. |
| Obraz zamrzl nebo je černý | Kroky 1 a 2 nahoře. |
| Původní CarPlay z auta je po použití SensPlay černý | SensPlay zavři, odpoj iPhone a znovu ho připoj. Tuhle vadu znám z kódu, v autě jsem ji neviděl. |
| Couvací kamera se neukázala nebo se zasekla | Aplikaci přestaň používat, odinstaluj ji a napiš hned do [Issues](../../../issues/new/choose). |
| Aplikace píše, že to minule spadlo krátce po připojení iPhonu | Okno mezi budíky a přibližování dvěma prsty proto sama vypnula. Jestli auto v tu chvíli jen vypnulo proud, zapni je znovu. Jinak je nech vypnuté a napiš mi do [Issues](../../../issues/new/choose), co jsi měl(a) připojené. |
| Úvodní stránka reaguje až na druhé nebo třetí ťuknutí | Do verze 0.8.2 se to stávalo v Dlaždicích, Klidu a Krajině. Když se to stane i s 0.8.3, napiš mi do [Issues](../../../issues/new/choose), ve kterém motivu, a v Nastavení, Motiv a auto vyber Původní. |
| Místo Nastavení se otevře nabídka auta | V Dlaždicích a Krajině je ikona Nastavení blízko horní lišty auta. Nabídku zavři a ťukni kousek níž. Od 0.8.1 je ikona od lišty dál. |
| V aplikaci se něco zmáčkne samo | V Pokusech na třetí straně vypni Brát i dotyk, který auto hned zruší, a napiš mi do [Issues](../../../issues/new/choose). |
| Jazyk aplikace se sám přepnul | Vada 0.8.0 a starších, od 0.8.1 má být pryč. Ťukej na tlačítko jazyka v Nastavení nahoře, dokud tam nebude ten správný, a když se to stane i s 0.8.3, napiš mi. |
| Mezi budíky chybí název skladby | Někdy se vrátí s další skladbou. Když ne, zaparkuj, odpoj iPhone a znovu ho připoj. Příčinu zatím neznám. Název taky zmizí asi 8 vteřin po pozastavení hudby a vrátí se, když zase hraje. |
| Mapa mezi budíky zmizela | Odpoj a připoj iPhone. Když mizí pořád, okno mezi budíky vypni. |
| Aplikace píše, že s verzí CarPlay v tomhle autě neumí pracovat | Nic v autě nezměnila. Číslo, které ukazuje, napiš do hlášení a aplikaci odinstaluj. |
| Homebrew soubor nevidí | Zkontroluj, že je flashka FAT32 a soubor má celé jméno `SensPlay_v0.8.3.vbf`. |
| SensPlay nemá v nabídce auta ikonu | Známá vada. Stalo se to s 0.7.2. S 0.8.2 soubory ikony hned po instalaci ve V60 byly a po dalším startu displeje chyběly. Aplikace se i tak otevře. Zkus bod 34 ze seznamu [Co vyzkoušet](co-vyzkouset.md) a napiš mi. |
| Displej se restartoval | Aplikaci odinstaluj a napiš hned do [Issues](../../../issues/new/choose). Když se restartuje dokola, krok 4 nahoře. |

## 8. Jak aplikaci odinstalovat

1. Odpoj iPhone a aplikaci zavři.
2. Otevři **Homebrew**, ťukni na **Apps** a potom na **Manage**.
3. Najdi **SensPlay** a odinstaluj ho.
4. Zamkni auto a nech ho asi 30 minut stát, ať displej naběhne znovu. Pak iPhone připoj. Má běžet původní CarPlay z auta.

Když aplikace v seznamu zůstane, podívej se znovu potom. Homebrew ji někdy odebere až při dalším startu displeje.

> **Co je ověřené:** v jednom V60 s IHU 3.2 odebrání dřívější verze této aplikace fungovalo. Totéž píšou autoři Homebrew o svém autě. Se SensPlay 0.8.0 a novějším jsem ho ještě nezkoušel. Když to zkusíš, napiš mi, jak to dopadlo.

Aplikace je udělaná tak, aby neměnila soubory ani nastavení auta. Větší obraz drží jen v paměti, další start displeje ho vrátí.

## 9. Jak mi dát vědět

Projdi seznam **[Co vyzkoušet](co-vyzkouset.md)**. Pak vyplň krátké hlášení na GitHubu: **[Issues](../../../issues/new/choose)**. Když ti aplikaci někdo dal a účet na GitHubu nemáš, vyplň [HLASENI.txt](HLASENI.txt) a pošli ho jemu. Přidej fotku, když je co vidět. Nejvíc pomůže čas, kdy se to stalo.

> **Hlášení na GitHubu vidí každý.** Nedávej do něj SPZ, VIN, adresu, polohu, jména ani záznam z flashky.

**Záznam:** nikam ho neposílej a nezveřejňuj. Můžeš se do něj podívat sám(a): na jednom z prvních řádků je za slovem `DiPO.exe` číslo programu CarPlay a v hlášení mi stačí to. Aplikace si pamatuje jen poslední tři spuštění.

**Jak záznam uložit:** flashka a iPhone nejdou zároveň. Ve V60 auto flashku zablokuje, dokud je iPhone připojený kabelem, a pustí místo ní CarPlay. Jak se chovají jiná auta, nevím, proto to všude dělej v tomhle pořadí:

1. Vyzkoušej, co chceš, s připojeným iPhonem.
2. Zaparkuj a odpoj iPhone. Aplikaci nezavírej.
3. Zasuň flashku.
4. V **Nastavení** ťukni u záznamu na **Uložit** a počkej, až aplikace napíše **Uloženo**. Záznam je na flashce ve složce `CarPlayV60-zaznam`.
5. Flashku vytáhni. Pak můžeš iPhone zase připojit.

**Co v záznamu je:** číslo programu CarPlay, nastavení aplikace, jazyk auta, kdy aplikace běžela a kdy se měla otevřít po nastartování, kdy se připojil iPhone, kdy byla kamera nebo hovor, kdy běžela navigace, jak plynulý byl obraz, kam a kdy jsi ťukl(a) na stránkách samotné aplikace, dojezd, spotřeba a tlaky. **Co do něj aplikace nepíše:** kam ťukáš v CarPlay, polohu, cíl cesty, názvy skladeb, kontakty ani jméno telefonu.

> Volbu **Přidat i vlastní záznamy auta** v Pokusech nech vypnutou. Přidala by soubory `restart-`, které píše auto. Může v nich být jeho číslo nebo názvy připojených telefonů.

Záznam nedávej na GitHub, na fórum ani do skupiny. Na fotkách zakryj SPZ, adresu a jména.

## 10. Licence

Aplikace je zdarma. Prosím, neprodávej ji. Licence je GPL-2.0. Úplný zdrojový kód je v tomhle repozitáři.
