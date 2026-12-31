# CarPlay TEST 0.7.0
## Návod pro testery

> **Tohle je návrh. Verze 0.7.0 ještě nevyšla a není co instalovat.**
> Návod popisuje, co má 0.7.0 umět. Názvy, pořadí a chování ještě srovnáme s hotovou verzí a doplníme obrázky. Co se opravdu zkoušelo v autě, je v [README](../README.md#co-se-zkoušelo-v-autě).

Díky, že aplikaci zkoušíš. Návod je pro každého, kdo umí zapojit flashku. Přečti si ho celý, než začneš.

> **Než začneš**
>
> - Je to neoficiální zkušební aplikace. Není od Volva ani od Applu.
> - Instalace neoficiálních programů může displej auta poškodit. Instaluješ na vlastní riziko a bez záruky.
> - Instaluj a zkoušej poprvé jen v zaparkovaném autě. Za jízdy v aplikaci nic nenastavuj.

## 1. Co aplikace dělá

CarPlay v autě Volvo se Sensusem zabírá jen část prostřední obrazovky. Aplikace ho ukáže větší. Přidá úvodní stránku s hodinami a zkratkami. Na velkém displeji za volantem umí mezi budíky ukázat mapu z iPhonu, hodiny nebo co hraje.

## 2. Co potřebuješ

- Volvo se Sensusem 3.2 a se zapnutým Apple CarPlay. Jinou verzi nám napiš předem, než něco nainstaluješ.
- V autě nainstalované **Homebrew**. Je to obchod s neoficiálními aplikacemi pro Sensus.
- iPhone a kabel.
- Flashku ve formátu FAT32. Na počítači ji tak naformátuješ v nabídce Formátovat. **Formátování smaže všechno, co na ní je.**
- Soubor aplikace s koncovkou `.vbf`. Bude v Releases, až verze vyjde.

> **Displej za volantem má dvě velikosti.** Mezi budíky jsme aplikaci zkoušeli jen na velkém, 12,3". Na menším, 8", se tam nejspíš neukáže nic. Prostřední obrazovky se to netýká.

## 3. Instalace

1. Když už máš v autě jinou aplikaci pro velký CarPlay (CarPlay Full, Lysview a podobné), odinstaluj ji. Dvě takové vedle sebe se ruší.
2. Na flashce vytvoř složku, třeba `carplay`, a soubor `.vbf` do ní zkopíruj. Musí být ve složce, jinak ho může auto samo nabídnout jako svou aktualizaci. Takovou nabídku odmítni.
3. Odpoj iPhone od auta. Když aplikaci jen aktualizuješ, zavři ji.
4. Zapoj flashku a na displeji otevři **Homebrew**.
5. Ťukni na **Repositories**, potom na **Install from USB**. Otevři složku a vyber soubor.
6. Počkej, až Homebrew napíše, že je hotovo. Flashku vytáhni.

Aplikaci najdeš mezi ostatními pod názvem **CarPlay TEST**.

## 4. První spuštění

1. Nech iPhone odpojený.
2. Restartuj displej: podrž tlačítko Domů pod obrazovkou, dokud obrazovka nezhasne a znovu nenaběhne. Může to trvat i půl minuty.
3. Otevři **CarPlay TEST**. Ukáže se úvodní stránka.
4. Připoj iPhone kabelem.
5. Ťukni na první ikonu dole. CarPlay se otevře přes celou plochu.

Když je CarPlay malý, odpoj iPhone a znovu ho připoj.

## 5. Úvodní stránka

Dole je pět ikon:

| Ikona | Co udělá |
|---|---|
| Telefon se šipkou | Otevře CarPlay. |
| Šipka | Otevře navigaci v iPhonu. |
| Nota | Otevře hudbu. |
| Sluchátko | Otevře telefon. |
| Budík | Zapne a vypne okno mezi budíky. |

- Šedé ikony čekají na iPhone.
- Kolečko vpravo nahoře otevře **Nastavení**.
- Z CarPlay se vrátíš ikonou auta v jeho dolní liště. Když tam není, je nahoře malá záložka.
- Tlačítko Domů pod obrazovkou zmenší aplikaci do dlaždice. Ťuknutím na dlaždici ji zase zvětšíš.

## 6. Nastavení

| Volba | Co znamená |
|---|---|
| Po otevření aplikace rovnou CarPlay | Přeskočí úvodní stránku. |
| Po připojení iPhonu rovnou CarPlay | CarPlay se otevře hned, jak iPhone připojíš. |
| Tlačítko z CarPlay zpět do aplikace | Ikona auta v dolní liště CarPlay. |
| Navigace | Kterou navigaci otevře ikona se šipkou. |
| Záznam pro hledání chyb, Uložit | Uloží na flashku záznam o tom, co aplikace dělala. Viz kapitola 9. |
| Přibližování dvěma prsty | Mapu přiblížíš dvěma prsty. Začne platit po novém připojení iPhonu. Apple Mapy k tomu potřebují iOS 26. |

### Mezi budíky

Nejdřív to povol v autě: **Nastavení, Moje auto, Displeje, Informace na displeji řidiče, Zobrazit mapu**. Názvy se můžou v tvém autě trochu lišit. V navigaci auta nezadávej trasu, jinak se ukáže její mapa.

| Volba | Možnosti |
|---|---|
| Když nejedeš podle navigace | Hodiny a datum, Jen hodiny, Co hraje, Původní |
| Když jedeš podle navigace v iPhonu | Mapa, Mapa a co hraje, Hodiny |
| Záběr mapy | Blízké okolí, Širší okolí. Změní se, až iPhone odpojíš a připojíš. **Nech Blízké okolí.** Se širším v 0.6.0 mapa za jízdy zmizela. Oprava v autě ještě neběžela. |
| Pozadí za hodinami | Hory, Žádné |
| Barva hodin a textu | Čtyři barvy |

### Zkoušky

Tady jsou věci, které nejsou hotové. **Nech je vypnuté**, dokud tě o ně nepožádáme. Nejvíc to platí pro **Otevřít po nastartování auta**.

### Pneumatiky

Některá auta posílají tlaky, jiná ne. Údaje jsme ještě neověřili. Když aplikace ohlásí nízký tlak, změř ho. Když nehlásí nic, neznamená to, že je vše v pořádku. Řiď se varováním auta.

## 7. Když se něco pokazí

| Co se děje | Co udělat |
|---|---|
| CarPlay je malý nebo oříznutý | Odpoj iPhone a znovu ho připoj. Když to nepomůže, restartuj displej bez iPhonu a otevři nejdřív aplikaci. |
| Obraz zamrzl nebo je černý | Odpoj iPhone. Když to nepomůže, restartuj displej: podrž tlačítko Domů pod obrazovkou, dokud nezhasne. |
| Couvací kamera se neukázala nebo se zasekla | Aplikaci přestaň používat a odinstaluj ji. Napiš nám. |
| Mapa mezi budíky zmizela | Odpoj a připoj iPhone. Když mizí pořád, okno mezi budíky vypni. |
| Aplikace píše, že s verzí CarPlay v tomhle autě neumí pracovat | Nic v autě nezměnila. Vyfoť číslo, které ukazuje, pošli nám ho a aplikaci odinstaluj. |
| Homebrew soubor nevidí | Zkontroluj, že je flashka FAT32 a soubor má celé původní jméno s koncovkou `.vbf`. |
| Displej se restartuje pořád dokola | Odpoj iPhone i flashku a napiš nám. Nic dalšího neinstaluj. |

Za jízdy nic z toho neřeš. Nejdřív zastav na bezpečném místě.

## 8. Jak aplikaci odinstalovat

1. Odpoj iPhone a aplikaci zavři.
2. Otevři **Homebrew**, ťukni na **Apps** a potom na **Manage**.
3. Najdi **CarPlay TEST** a odinstaluj ho.
4. Restartuj displej bez iPhonu. Pak iPhone připoj. Poběží původní CarPlay z auta.

Aplikace je udělaná tak, aby neměnila soubory ani nastavení auta. Větší obraz drží jen v paměti, restart ho vrátí.

## 9. Jak nám dát vědět

Projdi seznam **[Co vyzkoušet](co-vyzkouset.md)**. Pak vyplň krátké hlášení na GitHubu: **[Issues](../../../issues/new/choose)**. Když účet na GitHubu nemáš, zkopíruj text ze souboru [HLASENI.txt](HLASENI.txt), vyplň ho a pošli zprávou tomu, kdo ti aplikaci dal. Přidej fotku, když je co vidět. Nejvíc pomůže čas, kdy se to stalo.

> **Hlášení na GitHubu vidí každý.** Nedávej do něj SPZ, VIN, adresu, polohu, jména ani záznam z flashky. Napiš jen, že záznam máš.

**Kdy uložit záznam:** když se něco pokazilo. **Pošli ho, až když tě o něj požádáme.**

1. Odpoj iPhone a zapoj prázdnou flashku.
2. V aplikaci otevři **Nastavení** a u záznamu ťukni na **Uložit**. Počkej na **Uloženo na flashku**.
3. Složku `CarPlayV60-zaznam` si nech v počítači. Než ji pošleš, zabal ji do jednoho souboru ZIP.

Záznam ulož co nejdřív. Aplikace si pamatuje jen poslední tři spuštění.

**Co má v záznamu 0.7.0 být** (před vydáním to ověříme na skutečném souboru): kdy aplikace běžela, kdy se připojil iPhone, kdy byla kamera nebo hovor, jak plynulý byl obraz, dojezd, spotřeba a tlaky. **Co v něm být nemá:** poloha, názvy skladeb, kontakty ani jméno telefonu.

> Když ve složce uvidíš soubory, které začínají `restart-`, smaž je a neposílej je. Píše je auto a může v nich být jeho číslo nebo názvy připojených telefonů.

Až tě o záznam požádáme, napíšeme ti i soukromou cestu, jak ho poslat. Nedávej ho na GitHub, na fórum ani do skupiny. Na fotkách zakryj SPZ, adresu a jména.

## 10. Licence

Aplikace je zdarma. Prosíme, neprodávej ji. Licence je GPL-2.0. Úplný zdrojový kód zveřejníme spolu s aplikací.
