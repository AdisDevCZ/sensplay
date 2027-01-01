# SensPlay 0.7.2
## Návod pro testery

> **Verze 0.7.2 zatím neběžela v žádném autě**
>
> - Prošla jen zkouškami na počítači. Předchozí verze 0.7.0 měla 31. 12. 2026 krátkou zkoušku v jednom V60 s jednotkou IHU 3.2 (IHU je počítač, který řídí prostřední displej) a displejem řidiče 12,3", a to ve stoje. Delší jízdu zatím nikdo nevyzkoušel ani s jednou.
> - Do verze 0.7.0 se aplikace jmenovala CarPlay TEST.
> - **Poprvé ji zkoušej jen v zaparkovaném autě.** Neinstaluj ji těsně před cestou, na které displej potřebuješ.
> - **Nezapínej Mapu mezi budíky počítá videočip** (ve Zkouškách) ani **Širší okolí** mapy. Jsou to nejrizikovější části.
> - **Když se něco pokazí:** odpoj iPhone, restartuj displej, aplikaci už neotvírej a odinstaluj ji. Postup je v kapitolách 7 a 8. Píšeme tam i to, co z něj sami ověřené nemáme.

Díky, že aplikaci zkoušíš. Návod je pro každého, kdo umí zapojit flashku. Přečti si ho celý, než začneš.

> **Než začneš**
>
> - Je to neoficiální zkušební aplikace. Není od Volva ani od Applu.
> - Instalace neoficiálních programů může displej auta poškodit. Instaluješ na vlastní riziko a bez záruky.
> - Za jízdy v aplikaci nic nenastavuj.
> - Mluví česky a anglicky. Jazyk přepneš v Nastavení tlačítkem vpravo nahoře.

## 1. Co aplikace dělá

CarPlay v autě Volvo se Sensusem zabírá jen část prostřední obrazovky. Aplikace ho ukáže větší. Přidá úvodní stránku s hodinami a zkratkami. Na velkém displeji za volantem umí mezi budíky ukázat mapu z iPhonu, hodiny nebo co hraje.

![Úvodní stránka](img/home-en.png "Úvodní stránka. Auto je kresba, model si vybereš v Nastavení.")

Obrázky v návodu jsou z anglické verze aplikace. Rozložení je v češtině stejné.

## 2. Co potřebuješ

- Volvo s jednotkou IHU 3.2, ve kterém už **funguje původní Apple CarPlay od Volva**. Aplikace ho jen zvětší, sama ho nepřidá. Když v autě aktivovaný není, iPhone podle zpráv od jiných lidí neuvidí. Když máš jinou verzi IHU nebo ji neznáš, nejdřív se zeptej v [Issues](../../../issues/new/choose), než něco nainstaluješ. Ověřený návod, kde ji v autě najít, zatím nemáme.
- V autě nainstalované **Homebrew**. Je to obchod s neoficiálními aplikacemi pro Sensus.
- iPhone a kabel, i když máš bezdrátový adaptér. První zkoušku udělej s kabelem.
- Flashku ve formátu FAT32. Na počítači ji tak naformátuješ v nabídce Formátovat. **Formátování smaže všechno, co na ní je.**
- Soubor `SensPlay_v0.7.2.vbf`. Bude v Releases, až verzi zveřejníme. Do té doby si ho můžeš [sestavit](build.md).

### Co čekat ve tvém autě

Na modelu nezáleží. Rozhoduje jednotka, verze programu CarPlay v autě a displej za volantem. **Aplikace zatím běžela jen v jednom autě, ve V60.**

| Výbava | Co čekat | Jak to víme |
|---|---|---|
| IHU 3.2, program CarPlay `4971FD1F`, displej řidiče 12,3" | Všechno, co aplikace nabízí | V jednom V60, verze 0.7.0 a jen ve stoje. Verze 0.7.2 jen na počítači |
| IHU 3.2, program CarPlay `0F5D5C05` | Velký CarPlay a úvodní stránka. **Mezi budíky nic** (mapa, hodiny ani skladba), ikony navigace, hudby a telefonu zůstanou šedé a aplikace se neotevře po nastartování | Z kódu a emulátoru, ne z auta |
| IHU 3.0, program CarPlay `D9E75D0D` nebo `08B3C81F` | **Zatím prosím neinstaluj.** Několik funkcí by chybělo | Z kódu. V takovém autě aplikace neběžela |
| Displej řidiče 8" | Mezi budíky se nejspíš neukáže nic. Prostřední obrazovka by měla fungovat | Odhad, nikdo to nezkoušel |
| Neznámý program CarPlay | Aplikace je udělaná tak, aby nic nezměnila a ukázala číslo programu. Napiš ho do hlášení | Jen emulátor |
| Novější auta s Androidem v prostřední obrazovce | Nepůjde. Aplikace je jen pro Sensus | Je to jiný systém |

- **Zkratky na úvodní stránce:** navigace, hudba a telefon fungují, jen když je zapnuté okno mezi budíky. S displejem 8" nejspíš půjdou taky.
- **Bezdrátový adaptér:** aplikace sama bezdrátový CarPlay nepřidá, Sensus ho umí jen přes USB. S adaptérem by velký CarPlay jít měl, ale nemáme to vyzkoušené. Řiď se rámečkem níž.
- **Číslo programu nepoznáš podle modelu ani roku** a předem ho zjišťovat nemusíš. Když ho aplikace nezná, po otevření to napíše a číslo ukáže. Pošli ho do [Issues](../../../issues/new/choose), aplikaci odinstaluj a dál nepokračuj.
- **Jak poznáš 0F5D5C05:** po zapnutí okna mezi budíky stránka napíše, že s verzí CarPlay v tomhle autě mapa zatím nejde. Číslo je i v prvních řádcích záznamu (kapitola 9), za slovem `DiPO.exe`.

> **Máš bezdrátový adaptér? Nech okno mezi budíky vypnuté.**
>
> - Zapnuté okno může s adaptérem pokazit i velký CarPlay na prostřední obrazovce.
> - Než přejdeš z kabelu na adaptér, okno vypni: **Nastavení, Mezi budíky, Vypnuto**. Teprve potom zapoj adaptér.
> - Bez okna nejde mapa, hodiny ani skladba mezi budíky. Ikony navigace, hudby a telefonu zůstanou šedé. Není to chyba.
> - Když se CarPlay s adaptérem nenačte, zkontroluj, že je okno vypnuté, adaptér odpoj a znovu zapoj.

## 3. Instalace

1. Když už máš v autě jinou aplikaci pro velký CarPlay (CarPlay Full, Lysview a podobné), odinstaluj ji. Dvě takové vedle sebe se ruší.
2. Na flashce vytvoř složku, třeba `carplay`, a soubor `SensPlay_v0.7.2.vbf` do ní zkopíruj. Musí být ve složce, jinak ho může auto samo nabídnout jako svou aktualizaci. Takovou nabídku odmítni.
3. Odpoj iPhone od auta. Když aplikaci jen aktualizuješ, zavři ji a starou verzi neodinstalovávej, jinak přijdeš o nastavení. Instalace přes starší verzi v autě vyzkoušená není.
4. Zapoj flashku a na displeji otevři **Homebrew**.
5. Ťukni na **Repositories**, potom na **Install from USB**. Otevři složku a vyber soubor.
6. Počkej, až Homebrew napíše, že je hotovo. Flashku vytáhni.

Aplikaci najdeš mezi ostatními pod názvem **SensPlay**.

## 4. První spuštění

1. Nech iPhone odpojený.
2. Restartuj displej: podrž tlačítko Domů pod obrazovkou, dokud obrazovka nezhasne a znovu nenaběhne. Může to trvat i půl minuty.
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
| Budík | Zapne okno mezi budíky. Když je zapnuté, každé ťuknutí přepne mezi mapou z iPhonu (čárka pod ikonou) a stálými hodinami (tečka). Když máš zvoleno Mapa a co hraje, vrátí se jen Mapa a musíš to zvolit znovu. Okno vypneš v Nastavení, Mezi budíky. |

- Navigace, hudba a telefon jsou šedé, dokud nepřipojíš iPhone **a nezapneš okno mezi budíky** poslední ikonou. Po zapnutí může být potřeba iPhone odpojit a připojit.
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
| Písmo | Dnešní, Oblé, Patkové, Vysoké, Technické, Široké |
| Tloušťka | Pět stupňů, ťuknutím nebo tažením |
| Velikost | Malé, Střední, Velké |
| Barva hodin | Osm barev |

Hodiny se změní hned. Nabídku zavřeš křížkem. **Vrátit původní vzhled** vrátí oboje hodiny do podoby po instalaci. Nové styly jsme v autě ještě neviděli.

![Styl hodin](img/clock-style-en.png "Nabídka stylu hodin, tady anglicky")

## 6. Nastavení

Po instalaci je zapnuté jen tlačítko z CarPlay zpět do aplikace a navigace je Waze. Všechno ostatní je vypnuté.

| Volba | Co znamená |
|---|---|
| Čeština (vpravo nahoře) | Jazyk. Tlačítko střídá Čeština, English a Auto. Auto se řídí jazykem auta, v autě jsme to ještě nezkoušeli. |
| Po otevření aplikace rovnou CarPlay | Přeskočí úvodní stránku. |
| Po připojení iPhonu rovnou CarPlay | CarPlay se otevře hned, jak iPhone připojíš. |
| Tlačítko z CarPlay zpět do aplikace | Ikona auta v dolní liště CarPlay. |
| Navigace | Waze, Google Mapy nebo Apple Mapy. V autě jsme zkoušeli Waze a Google Mapy. |
| Záznam pro hledání chyb, Uložit | Uloží na flashku záznam o tom, co aplikace dělala. Viz kapitola 9. |
| Vzhled auta | Model auta na úvodní stránce, nebo vlastní obrázek z flashky. Viz níž. |
| Přibližování dvěma prsty | Mapu přiblížíš dvěma prsty. Začne platit po novém připojení iPhonu. Apple Mapy k tomu potřebují iOS 26. |

![Nastavení](img/settings-en.png "Nastavení")

### Mezi budíky

Nejdřív to povol v autě: **Nastavení, Moje auto, Displeje, Informace na displeji řidiče, Zobrazit mapu**. Názvy se můžou v tvém autě trochu lišit. V navigaci auta nezadávej trasu, jinak se ukáže její mapa.

| Volba | Možnosti |
|---|---|
| Vypnuto, Zapnuto | Celé okno mezi budíky. Po instalaci je vypnuté. **S bezdrátovým adaptérem ho nech vypnuté.** |
| Když nejedeš podle navigace | Hodiny a datum, Jen hodiny, Co hraje, Okno auta. Po instalaci platí Okno auta, tedy bez hodin. |
| Když jedeš podle navigace v iPhonu | Mapa, Mapa a co hraje, Hodiny. Po instalaci platí Mapa. S volbou Mapa a co hraje zůstane mapa v plné šířce a nahoře a dole se o kousek ořízne. V autě jsme to ještě neviděli. |
| Záběr mapy | Blízké okolí, Širší okolí. Změní se, až iPhone odpojíš a připojíš. **Nech Blízké okolí.** Se širším v 0.6.0 mapa za jízdy zmizela. Oprava v autě ještě neběžela. |
| Pozadí za hodinami | Hory, Žádné |
| Barva hodin a textu | Čtyři barvy. Přednost má barva zvolená ve stylu hodin (kapitola 5). |

![Mezi budíky](img/dials-en.png "Nastavení Mezi budíky")

### Vzhled auta

V Nastavení otevři **Vzhled auta** a ťukni na svůj model: V60, S60, V90, S90, XC60, XC90 nebo XC40. Změní se kresba na úvodní stránce i v dlaždici. Na ničem jiném to nezáleží, s jiným modelem vyber ten nejpodobnější. **Základní** je obecná kresba, kterou aplikace ukazuje po instalaci.

Tlačítko **Pozadí** vlevo nahoře nad autem mění, co je za ním: Hory, Černá, Studio, Polární záře. Každé ťuknutí ukáže další.

![Vzhled auta](img/look-en.png "Vzhled auta")

Místo kresby můžeš mít **vlastní obrázek**:

1. Připrav obrázek auta šikmo zepředu, přídí doleva, s průhledným pozadím. Ořízni ho těsně kolem auta.
2. Ulož ho jako PNG pod názvem `auto.png`, široký 660 bodů. Větší než 1320 × 580 bodů nebo 1 MB aplikace nevezme.
3. Zkopíruj ho na flashku přímo, ne do složky. Flashku zapoj do auta.
4. Na stránce Vzhled auta přepni vpravo nahoře na **Vlastní obrázek** a ťukni na **Načíst z flashky**. Pak ji můžeš vytáhnout.

Dokud platí vlastní obrázek, model se nevolí. Zpátky ke kresbě vede tlačítko **Původní auto**. Když aplikace při načítání obrázku skončí, příště ho sama vypne a na téhle stránce nabídne **Zkusit znovu**. Použij jen obrázek, na který máš právo. Aplikace ho nikam neposílá.

### Zkoušky

Tlačítko **Zkoušky** v Nastavení vede na věci, které nejsou hotové. **Nech je vypnuté**, dokud tě o ně nepožádáme. Nejvíc to platí pro **Mapu mezi budíky počítá videočip** a **Otevřít po nastartování auta**. **Mapa i přes bezdrátový adaptér** je jen pro bod 28 v seznamu zkoušek a **Nižší mapa od iPhonu ke skladbě** jen k bodu 30.

### Pneumatiky

Když auto posílá tlaky, ukážou se po ťuknutí na auto na úvodní stránce. Některá auta je neposílají. Údaje jsme ještě neověřili. Když aplikace ohlásí nízký tlak, změř ho. Když nehlásí nic, neznamená to, že je vše v pořádku. Řiď se varováním auta.

## 7. Když se něco pokazí

Za jízdy nic neřeš. Nejdřív zastav na bezpečném místě. Pak jdi po řadě a přestaň, jakmile je displej v pořádku:

| Krok | Co o něm víme |
|---|---|
| **1. Odpoj iPhone** a flashku. | Ve V60 to vrátilo správnou velikost CarPlay. |
| **2. Restartuj displej:** podrž tlačítko Domů pod obrazovkou, dokud nezhasne a neukáže se logo Volvo. | Postup uvádí Volvo v návodu k autu. Aplikace si zvětšení drží jen v paměti, restart ho má vrátit. |
| **3. Aplikaci už neotvírej a odinstaluj ji** podle kapitoly 8. | V jednom V60 s IHU 3.2 odebrání dřívější verze této aplikace fungovalo. **S verzí 0.7.2 jsme ho ještě nezkoušeli.** |
| **4. Displej se restartuje pořád dokola?** Nech iPhone odpojený a aplikaci neotvírej. Když displej vydrží zapnutý, hned ji odinstaluj. | Podle kódu se aplikace po instalaci sama nespouští, dokud nezapneš Otevřít po nastartování auta. V autě to vyzkoušené nemáme. |
| **5. Nepomohlo nic z toho?** Napiš hned do [Issues](../../../issues/new/choose) a nic dalšího neinstaluj. Poslední možnosti jsou tovární nastavení (Nastavení, Systém) a servis Volvo. | Tovární nastavení smaže tvoje osobní údaje. **Nevíme, jestli odstraní i aplikaci.** Servis může být placený. |

### Jednotlivé potíže

| Co se děje | Co udělat |
|---|---|
| CarPlay je malý nebo oříznutý | Odpoj iPhone a znovu ho připoj. Když to nepomůže, restartuj displej bez iPhonu a otevři nejdřív aplikaci. |
| CarPlay se s bezdrátovým adaptérem nenačte | Vypni okno mezi budíky, adaptér odpoj a znovu zapoj. Když to nepomůže, zkus kabel a typ adaptéru napiš do hlášení. Kde návod říká odpojit iPhone, odpoj adaptér. |
| Obraz zamrzl nebo je černý | Kroky 1 a 2 nahoře. |
| Couvací kamera se neukázala nebo se zasekla | Aplikaci přestaň používat, odinstaluj ji a napiš hned do [Issues](../../../issues/new/choose). |
| Mapa mezi budíky zmizela | Odpoj a připoj iPhone. Když mizí pořád, okno mezi budíky vypni. |
| Aplikace píše, že s verzí CarPlay v tomhle autě neumí pracovat | Nic v autě nezměnila. Číslo, které ukazuje, napiš do hlášení a aplikaci odinstaluj. |
| Homebrew soubor nevidí | Zkontroluj, že je flashka FAT32 a soubor má celé jméno `SensPlay_v0.7.2.vbf`. |
| Displej se restartoval | Aplikaci odinstaluj a napiš hned do [Issues](../../../issues/new/choose). Když se restartuje dokola, krok 4 nahoře. |

## 8. Jak aplikaci odinstalovat

1. Odpoj iPhone a aplikaci zavři.
2. Otevři **Homebrew**, ťukni na **Apps** a potom na **Manage**.
3. Najdi **SensPlay** a odinstaluj ho.
4. Restartuj displej bez iPhonu. Pak iPhone připoj. Má běžet původní CarPlay z auta.

Když aplikace v seznamu zůstane, restartuj displej a podívej se znovu. Homebrew ji někdy odebere až po restartu.

> **Co je ověřené:** v jednom V60 s IHU 3.2 odebrání dřívější verze této aplikace fungovalo. Totéž píšou autoři Homebrew o svém autě. S SensPlay 0.7.2 jsme ho ještě nezkoušeli. Když to zkusíš, napiš nám, jak to dopadlo.

Aplikace je udělaná tak, aby neměnila soubory ani nastavení auta. Větší obraz drží jen v paměti, restart ho vrátí.

## 9. Jak nám dát vědět

Projdi seznam **[Co vyzkoušet](co-vyzkouset.md)**. Pak vyplň krátké hlášení na GitHubu: **[Issues](../../../issues/new/choose)**. Když ti aplikaci někdo dal a účet na GitHubu nemáš, vyplň [HLASENI.txt](HLASENI.txt) a pošli ho jemu. Přidej fotku, když je co vidět. Nejvíc pomůže čas, kdy se to stalo.

> **Hlášení na GitHubu vidí každý.** Nedávej do něj SPZ, VIN, adresu, polohu, jména ani záznam z flashky. Záznamy a fotky, které nemají být veřejné, posílej přes soukromý formulář.

**Kdy uložit a poslat záznam:** když se něco pokazilo.

1. Odpoj iPhone a zapoj prázdnou flashku.
2. V aplikaci otevři **Nastavení** a u záznamu ťukni na **Uložit**. Počkej na **Uloženo na flashku**. Stránka napíše i jméno složky.
3. V počítači zabal složku `CarPlayV60-zaznam` do jednoho souboru ZIP.
4. Nahraj ho do soukromého formuláře a napiš tam stejnou přezdívku jako v hlášení. Google tu chce přihlášení a můžeme vidět účet, ze kterého nahráváš.

Záznam ulož co nejdřív. Aplikace si pamatuje jen poslední tři spuštění.

**Co v záznamu je:** číslo programu CarPlay, nastavení aplikace, jazyk auta, kdy aplikace běžela, kdy se připojil iPhone, kdy byla kamera nebo hovor, kdy běžela navigace, jak plynulý byl obraz, dojezd, spotřeba a tlaky. **Co do něj aplikace nepíše:** polohu, cíl cesty, názvy skladeb, kontakty ani jméno telefonu.

> Volbu **Přidat k záznamu zápisky auta** ve Zkouškách nech vypnutou. Přidala by soubory `restart-`, které píše auto. Může v nich být jeho číslo nebo názvy připojených telefonů.

Záznam nedávej na GitHub, na fórum ani do skupiny. Na fotkách zakryj SPZ, adresu a jména.

## 10. Licence

Aplikace je zdarma. Prosíme, neprodávej ji. Licence je GPL-2.0. Úplný zdrojový kód je v tomhle repozitáři.
