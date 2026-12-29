"""Append the next 25 manually curated plant entries with stable IDs and audited links.

No existing plant, seen record or bird taxonomy is changed. Contextual links
are explicitly recorded in the audit and phrased conditionally in the guide.
No host plant is inferred from the global coarse food dataset.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
WT='https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/'
WLT='https://www.wildlifetrusts.org/wildlife-explorer/'
FLORA='https://www.floravannederland.nl/planten/'
WINTER=[9,10,11,12,1,2];GROW=[4,5,6,7];ALL=list(range(1,13))
ROWS=[]
def S(title,months,detail):return dict(title=title,months=months,detail=detail)
def L(latin,kind,months,detail,explicit=False):return dict(latin=latin,kind=kind,months=months,detail=detail,evidence='species-explicit' if explicit else 'ecological-context')
def add(latin,dutch,english,category,summary,tips,confusion,seasons,distribution,source,links,extra=None):
 ROWS.append(dict(latin=latin,dutch=dutch,english=english,category=category,summary=summary,tips=tips.split('|'),confusion=confusion,seasons=seasons,distribution=distribution,source=source,links=links,extra=extra or []))
add('Quercus petraea','Wintereik','Sessile oak','Boom','Wintereik biedt eikels, insectenrijk blad en op oudere leeftijd soms holtes. Voor veel bosvogels is een oude, gevarieerde eikenomgeving waardevol.',
 'Bladeren hebben meestal een duidelijk langere steel dan bij zomereik.|De bladvoet mist doorgaans de opvallende oortjes van zomereik.|Eikels zitten vrijwel zonder lange gezamenlijke vruchtsteel aan de tak.',
 'Zomereik en kruisingen kunnen sterk lijken op wintereik. Bekijk blad en vruchten samen.',
 [S('Voorjaar en zomer',[4,5,6,7],'Jong blad en rupsen trekken insecteneters de kroon in.'),S('Najaar',[9,10,11],'Het eikelaanbod kan sterk verschillen tussen bomen en jaren.')],
 'Europa tot westelijk Azië. In België en Nederland plaatselijk inheems, vooral op wat drogere bosbodems.',WT+'sessile-oak/',
 [L('Garrulus glandarius','Eikels',[9,10,11],'Verzamelt en verstopt beschikbare eikels.',True),L('Columba palumbus','Eikels',[9,10,11,12,1,2],'Kan eikels benutten wanneer die bereikbaar zijn.'),L('Cyanistes caeruleus','Insecten',GROW,'Kan rupsen en kleine ongewervelden in de kroon zoeken.'),L('Dendrocopos major','Oudere bomen',ALL,'Kan geschikte oudere bomen gebruiken om voedsel te zoeken of een holte te maken.')])
add('Alnus incana','Witte els','Grey alder','Boom','Witte els draagt kleine zaden in houtige elzenpropjes. De wat grijzere bladeren en hun punt helpen de boom van zwarte els onderscheiden.',
 'Ovale bladeren hebben een duidelijke punt en een dubbel getande rand.|De bladonderkant is grijsgroen en vaak zacht behaard.|Kleine houtige elzenpropjes kunnen lang aan de takken blijven.',
 'Zwarte els heeft meestal rondere bladeren met een stompe of ingedeukte top. Kruisingen en aanplant kunnen herkenning bemoeilijken.',
 [S('Voorjaar en zomer',[3,4,5,6,7],'Katjes verschijnen vroeg; later vormt het blad een lichte kroon.'),S('Najaar en winter',WINTER,'Kleine zaden kunnen in de propjes of onder de boom worden gezocht.')],
 'Veel in noordelijk en midden-Europa en verder oostwaarts. In België en Nederland vooral aangeplant of verwilderd.',FLORA+'witte_els/',
 [L('Spinus spinus','Zaden',WINTER,'Kan kleine elzenzaden uit de propjes halen.'),L('Acanthis flammea','Zaden',WINTER,'Kan elzenpropjes op kleine zaden afzoeken.')])
add('Salix cinerea','Grauwe wilg','Grey willow','Struik','Grauwe wilg vormt vaak een brede, dichte struik op vochtige plekken. Het blad draagt rupsen en andere ongewervelden, terwijl het takkenstelsel dekking geeft.',
 'Brede ovale tot omgekeerd eironde bladeren hebben een grijzige behaarde onderkant.|Jonge takken zijn vaak dof en behaard.|De struik vertakt laag en draagt vroeg in het jaar katjes.',
 'Boswilg en andere wilgen lijken erop; kruisingen zijn algemeen. Eén blad is vaak onvoldoende voor zekerheid.',
 [S('Voorjaar',[3,4,5],'Katjes verschijnen vroeg en trekken insecten aan.'),S('Zomer',[6,7,8],'Rupsen en bladbewonende insecten leveren voedsel in dicht wilgenstruweel.')],
 'Grote delen van Europa en westelijk Azië. In de Lage Landen inheems op natte tot vochtige plekken, zoals moerassen en waterkanten.',WT+'grey-willow/',
 [L('Cyanistes caeruleus','Insecten',GROW,'Kan op blad en dunne twijgen naar ongewervelden zoeken.'),L('Phylloscopus trochilus','Struweel',[4,5,6,7,8],'Kan lage wilgenvegetatie gebruiken om te foerageren en dekking te vinden.')])
add('Sorbus torminalis','Elsbes','Wild service tree','Boom','Elsbes heeft opvallend gelobde bladeren en kleine bruine vruchten. In een gevarieerde bosrand levert de boom blad, bloei en vruchten voor verschillende dieren.',
 'Het blad heeft spitse driehoekige lobben en een getande rand.|Rijpe vruchten zijn bruin en vaak fijn gespikkeld.|De kroon is bij volwassen bomen breed en de schors krijgt kleine schubben.',
 'Esdoornbladeren staan tegenover elkaar en vormen gevleugelde zaden. Elsbes heeft verspreide bladeren en kleine vlezigere vruchten.',
 [S('Voorjaar en zomer',[5,6,7],'Witte bloeiwijzen trekken insecten; het blad draagt rupsen.'),S('Najaar',[9,10,11],'Bruine vruchten rijpen in de kroon en kunnen vogels aantrekken.')],
 'Midden- en Zuid-Europa en aangrenzende gebieden. In België plaatselijk inheems; in Nederland vooral zeldzaam aangeplant.',WT+'wild-service-tree/',
 [L('Turdus merula','Vruchten',[9,10,11],'Kan rijpe vruchten benutten wanneer die beschikbaar zijn.'),L('Turdus philomelos','Vruchten',[9,10,11],'Kan in vruchtdragende bosranden voedsel zoeken.')])
add('Sorbus aria','Meelbes','Common whitebeam','Boom','De witte onderkant van het blad geeft meelbes een zilverachtige indruk in de wind. De oranje-rode vruchten kunnen in het najaar door vogels worden benut.',
 'Het eenvoudige ovale blad heeft opvallende rechte zijnerven.|De onderkant is dicht witviltig behaard.|De vruchten zijn rond, oranje tot rood en dragen een donker kelkrestje.',
 'Lijsterbes heeft samengesteld blad. Meelbessen vormen een ingewikkelde groep met verwante soorten en kruisingen.',
 [S('Voorjaar en zomer',[5,6,7],'De bloei trekt insecten en het blad toont zijn lichte onderkant.'),S('Najaar',[9,10,11],'Oranje-rode vruchten kunnen na rijping vogels aantrekken.')],
 'Europa, vooral op wat warmere en kalkrijkere plaatsen. In de Lage Landen vooral aangeplant en plaatselijk verwilderd; de afbakening van verwante meelbessen is complex.',WT+'whitebeam/',
 [L('Turdus merula','Vruchten',[9,10,11],'Kan rijpe meelbesvruchten eten.'),L('Turdus viscivorus','Vruchten',[9,10,11,12],'Kan vruchtdragende bomen als voedselplek benutten.')])
add('Crataegus laevigata','Tweestijlige meidoorn','Midland hawthorn','Struik of boom','Deze meidoorn vormt dicht, doornig struikwerk. Bloemen, vruchten en dekking maken hem waardevol in hagen en bosranden.',
 'Bladeren zijn meestal minder diep gelobd dan bij eenstijlige meidoorn.|De bloemen hebben doorgaans twee of drie stijlen.|In een vrucht zitten meestal twee of drie harde steenkernen.',
 'Eenstijlige meidoorn en kruisingen kunnen sterk lijken. De naam is geen garantie dat elke bloem precies twee stijlen heeft.',
 [S('Voorjaar en zomer',[4,5,6,7],'Bloei trekt insecten; het dichte takkenstelsel kan dekking en nestplek bieden.'),S('Najaar en winter',WINTER,'Rode vruchten blijven soms lang beschikbaar.')],
 'West- en Midden-Europa. In België en Nederland inheems, onder meer in bossen en hagen op vaak rijkere bodem.',WT+'midland-hawthorn/',
 [L('Turdus pilaris','Vruchten',WINTER,'Kan rijpe meidoornvruchten benutten.'),L('Turdus iliacus','Vruchten',WINTER,'Kan op trek en in de winter in vruchtrijke hagen foerageren.'),L('Emberiza citrinella','Voedsel en dekking',WINTER,'Kan hagen met deze meidoorn als onderdeel van zijn voedsel- en schuilgebied gebruiken.',True)])
add('Rosa rubiginosa','Egelantier','Sweet briar','Struik','Egelantier combineert doornige dekking met bloemen en later bottels. De geurige bladeren helpen deze wilde roos herkennen.',
 'Samengestelde bladeren hebben kleine, getande deelblaadjes.|Bij wrijven kan het blad een appelachtige geur afgeven door kleine klieren.|De takken dragen kromme stekels; de bottels zijn meestal rood tot oranjerood.',
 'Wilde rozen kruisen gemakkelijk. Hondsroos mist meestal de uitgesproken appelgeur en veel van de bladklieren.',
 [S('Zomer',[6,7,8],'Enkelvoudige roze bloemen trekken insecten aan.'),S('Najaar en winter',WINTER,'Bottels en doornig takwerk blijven voedsel en dekking bieden.')],
 'Europa en aangrenzende gebieden. In België en Nederland plaatselijk inheems, onder meer in duinen en op kalkhoudende of droge bodem.',FLORA+'egelantier/',
 [L('Turdus merula','Bottels',WINTER,'Kan rijpe bottels of de zachte delen ervan benutten.'),L('Turdus pilaris','Vruchten',WINTER,'Kan in bottelrijke struwelen voedsel zoeken.')])
add('Sambucus racemosa','Trosvlier','Red elder','Struik','Trosvlier heeft rode vruchten in compacte, opstaande trossen. De struik brengt vroeg bloei en later zomerse vruchten in bosranden.',
 'Bladeren bestaan uit tegenoverstaande paren getande deelblaadjes en een eindblaadje.|De bloeiwijze is eerder eivormig of kegelvormig dan vlak.|De rijpe vruchten zijn felrood, niet zwart.',
 'Gewone vlier heeft doorgaans vlakke bloeiwijzen en zwarte rijpe vruchten. Bladeren van beide soorten lijken op elkaar.',
 [S('Voorjaar',[4,5,6],'De compacte lichte bloemtrossen trekken insecten aan.'),S('Zomer',[6,7,8],'Rode vruchten rijpen tussen het samengestelde blad.')],
 'Europa en gematigde noordelijke gebieden. In de Lage Landen plaatselijk in bossen en bosranden, deels aangeplant of verwilderd.',FLORA+'trosvlier/',
 [L('Turdus merula','Vruchten',[6,7,8],'Kan rijpe vruchten eten wanneer die beschikbaar zijn.'),L('Sylvia atricapilla','Struweel',[5,6,7,8],'Kan tussen het blad foerageren en dekking benutten.')])
add('Rhamnus cathartica','Wegedoorn','Purging buckthorn','Struik','Wegedoorn vormt dicht struikwerk met kleine donkere vruchten. De structuur is bruikbaar als schuil- en nestomgeving voor kleine vogels.',
 'Ovale bladeren hebben een fijn getande rand en enkele sterk gebogen nerven.|Bladeren staan vaak tegenover of bijna tegenover elkaar.|Een twijg kan eindigen in een scherpe doorn; rijpe vruchten zijn zwart.',
 'Sporkehout heeft doorgaans verspreide bladeren met een gave rand en geen twijgdoorn.',
 [S('Voorjaar en zomer',[5,6,7],'De struik loopt uit en kleine bloemen trekken insecten aan.'),S('Najaar en winter',WINTER,'Dicht takkenwerk biedt dekking, ook wanneer het blad weg is.')],
 'Europa en westelijk Azië. In België en Nederland inheems maar plaatselijk, vaak op wat rijkere of kalkhoudende bodem.',WT+'purging-buckthorn/',
 [L('Sylvia atricapilla','Beschutting',[4,5,6,7,8,9],'Kan dicht struweel als dekking en foerageerplek gebruiken.'),L('Prunella modularis','Struweel',ALL,'Kan laag, dicht takkenwerk benutten om te schuilen of te broeden.')])
add('Prunus cerasifera','Kerspruim','Cherry plum','Boom of struik','Kerspruim valt op door vroege bloei en later kleine pruimachtige vruchten. De soort wordt veel aangeplant en kan verwilderen.',
 'De witte tot lichtroze bloemen openen vaak zeer vroeg, vóór of met het jonge blad.|Het blad is eenvoudig, ovaal en fijn gezaagd.|Ronde vruchten zijn meestal geel of rood, afhankelijk van vorm of ras.',
 'Sleedoorn heeft doorgaans kleinere donkere vruchten en veel doorns; cultuurpruimen en kruisingen kunnen sterk op kerspruim lijken.',
 [S('Vroeg voorjaar',[2,3,4],'De vroege bloemen zijn een voedselbron voor insecten.'),S('Zomer',[6,7,8],'Rijpe of gevallen vruchten kunnen vogels aantrekken.')],
 'Van oorsprong Zuidoost-Europa en West-Azië. In België en Nederland veel aangeplant en geregeld verwilderd.',WT+'cherry-plum/',
 [L('Turdus merula','Vruchten',[6,7,8],'Kan zachte rijpe of gevallen vruchten benutten.'),L('Columba palumbus','Voedsel',[6,7,8],'Kan op beschikbare vruchten en ander voedsel in boomgaarden of hagen foerageren.')])
add('Malus domestica','Appel','Cultivated apple','Boom','Appelbomen leveren bloei, insecten en later vruchten. Vooral zachte valappels kunnen in de herfst en winter vogels voedsel bieden.',
 'Ovale bladeren hebben een getande rand en vaak een wat behaarde onderkant.|De bloesem is wit met vaak roze knoppen.|Vruchtgrootte, kleur en vorm verschillen sterk tussen rassen.',
 'Wilde appel en verwilderde zaailingen zijn niet altijd eenvoudig te scheiden van cultuurvormen en kruisingen.',
 [S('Voorjaar en zomer',[4,5,6,7],'Bloei trekt insecten; tussen blad en takken kunnen vogels voedsel zoeken.'),S('Najaar en winter',WINTER,'Zachte, bereikbare vruchten kunnen als voedselbron dienen.')],
 'Een wereldwijd geteelde cultuurplant met een complexe ontstaansgeschiedenis. In België en Nederland veel in boomgaarden, tuinen en verwilderde vorm.',
 'https://www.rhs.org.uk/fruit/apples/grow-your-own',
 [L('Turdus merula','Valfruit',WINTER,'Kan in zachte gevallen appels pikken.'),L('Turdus pilaris','Valfruit',WINTER,'Kan zachte appels als wintervoedsel benutten.'),L('Turdus iliacus','Vruchten',WINTER,'Kan bij beschikbaar zacht fruit foerageren.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/blackbird'])
add('Pyrus communis','Peer','Cultivated pear','Boom','Een perenboom biedt bloei, insecten en vruchten. Zachte gevallen peren kunnen vooral voor grondfoeragerende vogels bruikbaar zijn.',
 'Bladeren zijn eenvoudig, ovaal tot rond en vaak vrij glanzend.|De witte bloemen hebben meestal donkerdere helmknoppen.|De vruchten hebben bij veel rassen een versmalde hals, maar de vorm varieert.',
 'Wilde peren, cultuurvormen en kruisingen vormen een complex. Alleen vruchtvorm of bladglans is niet voldoende voor zekerheid.',
 [S('Voorjaar en zomer',[4,5,6,7],'Bloei en blad dragen insecten; een oude kroon biedt structuur.'),S('Najaar',[8,9,10,11],'Rijpe valvruchten kunnen zacht worden en vogels aantrekken.')],
 'Als cultuurplant in grote delen van Europa en ver daarbuiten. In de Lage Landen veel aangeplant en soms verwilderd; verwante wilde vormen zijn zeldzamer.',
 'https://www.rhs.org.uk/fruit/pears/grow-your-own',
 [L('Turdus merula','Valfruit',[8,9,10,11],'Kan zachte gevallen peren benutten.'),L('Turdus philomelos','Foerageerplek',[8,9,10,11],'Kan op de grond onder fruitbomen voedsel zoeken.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/blackbird'])
add('Vaccinium vitis-idaea','Rode bosbes','Cowberry','Dwergstruik','Rode bosbes is een lage, groenblijvende heester. De vruchten en de structuur van bosbesrijke vegetatie kunnen belangrijk zijn voor bos- en heidevogels.',
 'Kleine, leerachtige ovale bladeren blijven groen.|De bladrand is vaak wat omgerold en de lichte onderkant heeft donkere puntjes.|Rijpe vruchten zijn rond en rood; bloemen zijn klein en licht klokvormig.',
 'Blauwe bosbes heeft dunner blad, kantige groene twijgen en donkerblauwe vruchten.',
 [S('Voorjaar en zomer',[5,6,7],'Bloei trekt insecten; het lage blad blijft dekking geven.'),S('Najaar',[8,9,10,11],'De rode vruchten rijpen in lage bos- en heidevegetatie.')],
 'Koele en gematigde delen van het noordelijk halfrond. In België en Nederland plaatselijk op zure, vaak voedselarme bos- en heidebodems.',FLORA+'rode_bosbes/',
 [L('Tetrao urogallus','Ondergroei',[5,6,7,8,9,10],'Kan bosbesrijke ondergroei benutten voor voedsel en dekking.'),L('Lyrurus tetrix','Heide en bosrand',[5,6,7,8,9,10],'Kan lage bosbesvegetatie als onderdeel van geschikt heide- en bosrandhabitat gebruiken.')])
add('Rubus idaeus','Framboos','Raspberry','Struik','Framboos vormt losse, vaak stekelige stengels. Bloemen trekken insecten en zachte rijpe vruchten kunnen door vogels worden benut.',
 'Bladeren zijn samengesteld uit meestal drie tot vijf getande deelblaadjes.|De bladonderkant is opvallend witviltig.|De rode verzamelvrucht laat bij rijping los van een achterblijvende vruchtbodem.',
 'Andere bramen hebben vaak steviger stekels en donkere vruchten; gekweekte frambozenrassen kunnen anders gekleurde vruchten hebben.',
 [S('Voorjaar en zomer',[5,6,7],'Witte bloemen staan tussen het blad en trekken insecten.'),S('Zomer en najaar',[6,7,8,9],'Rijpe vruchten en dicht blad leveren voedselmogelijkheden en dekking.')],
 'Europa en noordelijk Azië; daarnaast veel gekweekt. In de Lage Landen in bossen, kapvlakten, ruigten en tuinen.',
 'https://www.rhs.org.uk/fruit/raspberries/grow-your-own',
 [L('Turdus merula','Vruchten',[6,7,8,9],'Kan zachte rijpe frambozen benutten.'),L('Sylvia borin','Struweel',[5,6,7,8,9],'Kan in bladerrijke ruigten en struiken foerageren en dekking vinden.')])
add('Rubus caesius','Dauwbraam','European dewberry','Struik','Dauwbraam groeit laag en vaak kruipend. De blauwberijpte vruchten en het dicht vertakte takkenwerk horen bij ruige randen en struwelen.',
 'De bladeren bestaan meestal uit drie deelblaadjes.|Dunne, fijn gestekelde stengels kunnen over de grond kruipen.|De donkere verzamelvrucht heeft vaak weinig, relatief grote deelvruchtjes en een blauwige waslaag.',
 'Gewone bramen vormen een grote groep. De waslaag, lage groei en vaak drietallige bladeren zijn samen nuttiger dan één kenmerk.',
 [S('Zomer',[6,7,8],'Bloemen trekken insecten; de lage takken bieden dekking.'),S('Zomer en najaar',[7,8,9,10],'Rijpe vruchten kunnen door vogels worden gegeten.')],
 'Europa en aangrenzende delen van Azië. In België en Nederland algemeen op veelal wat rijkere bodem, ook in duinen en langs rivieren.',FLORA+'dauwbraam/',
 [L('Turdus merula','Vruchten',[7,8,9,10],'Kan rijpe dauwbramen eten.'),L('Sylvia atricapilla','Struweel',[5,6,7,8,9],'Kan het lage struweel als dekking en foerageerplek benutten.')])
add('Ribes nigrum','Zwarte bes','Blackcurrant','Struik','Zwarte bes hoort bij vochtige struwelen maar wordt ook veel gekweekt. De zomerse vruchten zijn herkenbaar aan hun donkere kleur.',
 'Handnervige bladeren hebben meestal drie tot vijf lobben.|Het blad is vaak herkenbaar aromatisch bij wrijven.|De zwarte bessen hangen in korte trossen aan ongestekelde twijgen.',
 'Aalbes heeft doorgaans rode vruchten en mist de uitgesproken zwartebessengeur. Tuinrassen en kruisingen kunnen variëren.',
 [S('Voorjaar',[4,5],'Kleine bloemen verschijnen in hangende trosjes.'),S('Zomer',[6,7,8],'De donkere vruchten rijpen tussen het dichte blad.')],
 'Gematigd Europa en Azië. In de Lage Landen plaatselijk in vochtige bossen en struwelen, daarnaast veel aangeplant en verwilderd.',FLORA+'zwarte_bes/',
 [L('Turdus merula','Vruchten',[6,7,8],'Kan rijpe zwarte bessen benutten.'),L('Sylvia borin','Struweel',[5,6,7,8],'Kan dichte bessenstruiken gebruiken om te foerageren en te schuilen.')])
add('Ribes uva-crispa','Kruisbes','Gooseberry','Struik','Kruisbes vormt lage, stekelige struiken. Rijpe vruchten en de beschutte structuur kunnen vogels aantrekken.',
 'Kleine handvormig gelobde bladeren staan aan gestekelde twijgen.|Bij de knopen staan vaak één tot drie stevige stekels.|De vruchten zijn relatief groot en hebben duidelijke lengteribben; kleur en beharing variëren.',
 'Aalbes en zwarte bes hebben geen vergelijkbare knoopstekels en dragen hun kleinere vruchten in trossen.',
 [S('Voorjaar',[4,5],'Kleine bloemen hangen dicht bij de jonge bladeren.'),S('Zomer',[6,7,8],'Rijpe vruchten worden zachter en het takkenwerk blijft dicht.')],
 'Europa en aangrenzende gebieden; de grens tussen wilde en verwilderde vormen is niet altijd duidelijk. In België en Nederland lokaal wild, gekweekt en verwilderd.',
 'https://www.rhs.org.uk/fruit/gooseberries/grow-your-own',
 [L('Turdus merula','Vruchten',[6,7,8],'Kan zachte rijpe vruchten aanpikken of gevallen vruchten benutten.')])
add('Cirsium arvense','Akkerdistel','Creeping thistle','Kruid','Akkerdistel groeit vaak in groepen door ondergrondse uitlopers. De bloemhoofdjes trekken insecten en de zaden kunnen zaadeters voedsel bieden.',
 'Bladeren zijn stekelig maar de stengels hebben geen brede stekelvleugels.|De relatief kleine roze-paarse hoofdjes staan vaak met meerdere bij elkaar.|De plant vormt dikwijls dichte groepen door worteluitlopers.',
 'Speerdistel heeft doorgaans grotere hoofdjes en duidelijk stekelig gevleugelde stengels.',
 [S('Zomer',[6,7,8,9],'De bloemen trekken veel insecten aan.'),S('Najaar',[8,9,10,11],'Rijpe hoofdjes dragen kleine zaden met wit pluis.')],
 'Van oorsprong Europa en delen van Azië; elders ingevoerd. Algemeen in België en Nederland op verstoorde en grazige plekken.',WLT+'wildflowers/creeping-thistle',
 [L('Carduelis carduelis','Zaden',[8,9,10,11],'Kan zaden uit rijpe distelhoofdjes halen.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/goldfinch'])
add('Carduus nutans','Knikkende distel','Musk thistle','Kruid','De grote knikkende hoofdjes maken deze distel opvallend. Na de bloei blijven zaden beschikbaar voor zaadeters.',
 'Grote paarse bloemhoofdjes hangen bij rijping vaak over.|Het omwindsel heeft brede, afstaande, scherp gepunte schubben.|Bladeren en gevleugelde stengels zijn sterk stekelig.',
 'Andere distels kunnen eveneens overhangende hoofdjes hebben. Bekijk vooral het omwindsel en de stengelvleugels.',
 [S('Zomer',[6,7,8],'Bloemhoofdjes trekken insecten aan.'),S('Zomer en najaar',[8,9,10],'Rijpe zaden verschijnen tussen het lichte zaadpluis.')],
 'Grote delen van Europa en aangrenzende gebieden. In België en Nederland plaatselijk op open, vaak kalkrijke of verstoorde bodem.',FLORA+'knikkende_distel/',
 [L('Carduelis carduelis','Zaden',[8,9,10],'Kan rijpe distelhoofdjes op zaden afzoeken.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/goldfinch'])
add('Centaurea cyanus','Korenbloem','Cornflower','Kruid','Korenbloem is een bekende blauwe akkerbloem. Bloei en rijpende hoofdjes maken de plant bruikbaar voor insecten en zaadeters.',
 'De bloemhoofdjes zijn meestal helderblauw met grotere buitenste bloemetjes.|De bladeren zijn smal en vaak wat grijsgroen behaard.|De omwindselblaadjes hebben donkere, fijn gewimperde randen.',
 'Tuinmengsels kunnen afwijkende bloemkleuren bevatten. Andere centauries hebben andere bladeren en omwindsels.',
 [S('Voorjaar en zomer',[5,6,7,8],'Blauwe hoofdjes bloeien tussen andere akkerplanten.'),S('Zomer en najaar',[7,8,9,10],'Laat een deel van de hoofdjes uitrijpen voor zaden.')],
 'Een oude Europese akkerplant, inmiddels op veel plaatsen ingezaaid of verwilderd. In de Lage Landen zijn spontane akkerpopulaties veel schaarser dan vroeger.',WLT+'wildflowers/cornflower',
 [L('Carduelis carduelis','Zaden',[7,8,9,10],'Kan kleine zaden uit rijpe hoofdjes benutten.')])
add('Chenopodium album','Melganzenvoet','Fat-hen','Kruid','Melganzenvoet is een pionier van open, voedselrijke grond. De vele kleine zaden kunnen in kruidenrijke akkerranden lang voedsel bieden.',
 'Vooral jong blad en jonge toppen zijn vaak witachtig melig bestoven.|Bladeren zijn meestal ruitvormig tot driehoekig en onregelmatig getand.|Kleine groenige bloemen staan in dichte kluwens zonder opvallende kroonblaadjes.',
 'Andere ganzenvoeten en meldes lijken sterk. Bekijk blad, bestuiving en vruchtkenmerken samen.',
 [S('Zomer',[6,7,8],'De plant groeit snel en draagt onopvallende bloemkluwens.'),S('Najaar en winter',[9,10,11,12,1,2],'Kleine zaden kunnen op de plant en de grond beschikbaar zijn.')],
 'Grote delen van gematigde streken en elders ingeburgerd. Algemeen op open, rijke grond in België en Nederland.',
 'https://www.gardenorganic.org.uk/expert-advice/garden-management/weeds/weed-datasheets/fat-hen',
 [L('Linaria cannabina','Zaden',WINTER,'Kan kleine zaden zoeken in kruidenrijke vegetatie met melganzenvoet.'),L('Emberiza citrinella','Foerageergebied',WINTER,'Kan in open, zaadrijke akkerranden foerageren.'),L('Alauda arvensis','Foerageergebied',WINTER,'Kan op open grond met achtergebleven kleine zaden voedsel zoeken.')])
add('Polygonum aviculare','Gewoon varkensgras','Knotgrass','Kruid','Varkensgras groeit vaak laag over open of betreden bodem. De kleine zaden vormen een voedselmogelijkheid voor grondfoeragerende vogels.',
 'Dunne vertakte stengels groeien vaak liggend of opstijgend.|Kleine gave bladeren staan verspreid aan duidelijke knopen.|Bij de knopen zit een vliezig kokertje; kleine bloemen zitten in de bladoksels.',
 'Varkensgras is een complex van nauw verwante vormen. Zeker onderscheid kan meer detailkenmerken vragen.',
 [S('Voorjaar en zomer',[4,5,6,7,8],'Lage planten groeien op open plekken en vormen kleine bloemen.'),S('Najaar',[8,9,10,11],'Kleine zaden vallen op de bodem en kunnen door vogels worden gezocht.')],
 'Breed verspreid over gematigde gebieden en elders ingevoerd. Zeer algemeen op open, vaak betreden of verstoorde bodem in de Lage Landen.',
 'https://www.gardenorganic.org.uk/expert-advice/garden-management/weeds/weed-datasheets/knotgrass',
 [L('Linaria cannabina','Zaden',[8,9,10,11],'Kan kleine zaden zoeken op open grond met varkensgras.'),L('Alauda arvensis','Foerageerplek',[8,9,10,11],'Kan op open akkerbodem en in lage kruidenvegetatie foerageren.'),L('Passer domesticus','Foerageerplek',[8,9,10,11],'Kan op kale of dun begroeide grond naar kleine zaden zoeken.')])
add('Brassica napus','Koolzaad','Oilseed rape','Gewas','Koolzaad is een geteeld oliegewas. In vogelrijk boerenland kunnen vooral bereikbare, gemorste of achtergebleven zaden en ander akkerleven bruikbaar zijn.',
 'De bladeren zijn vaak blauwgroen en enigszins wasachtig.|Bovenste bladeren omvatten de stengel deels.|Vier gele kroonblaadjes vormen een kruis; later ontstaan lange smalle hauwen.',
 'Raapzaad en andere gele kruisbloemigen lijken sterk op koolzaad. Bloeiwijze, bladvoet en vruchten helpen bij het onderscheid.',
 [S('Voorjaar',[4,5,6],'Gele bloemen staan in grote aantallen boven het blad.'),S('Zomer en najaar',[7,8,9,10],'Bij rijping en oogst kunnen zaden op bereikbare plaatsen terechtkomen.')],
 'Een wereldwijd geteeld cultuurgewas dat in de Lage Landen ook langs wegen en akkers verwildert. Teelt en bloeitijd variëren per ras en zaaitijd.',FLORA+'koolzaad/',
 [L('Linaria cannabina','Zaden',[7,8,9,10],'Kan bereikbare kleine zaden op of naast akkers benutten.'),L('Columba palumbus','Akkergewas',ALL,'Kan op koolzaadakkers plantaardig voedsel zoeken.'),L('Emberiza calandra','Foerageergebied',WINTER,'Kan in geschikte open akkergebieden naar achtergebleven zaden zoeken.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/linnet'])
add('Avena sativa','Haver','Oat','Gewas','Haver draagt zijn korrels in een losse, vaak hangende pluim. Bereikbare restkorrels kunnen onderdeel zijn van wintervoedsel voor akkervogels.',
 'De bloeiwijze is een open pluim met hangende aartjes.|Bladeren zijn lang, smal en vlak.|Korrels zitten in afzonderlijke aartjes in plaats van in één dichte tarweachtige aar.',
 'Wilde haver en andere haverachtigen kunnen erop lijken. Baardvorm, aartjes en korrelkenmerken zijn voor zekerheid belangrijk.',
 [S('Voorjaar en zomer',[4,5,6,7],'De plant groeit en vormt de herkenbare losse pluim.'),S('Nazomer en winter',[8,9,10,11,12,1,2],'Restkorrels kunnen waar ze bereikbaar blijven vogels voedsel bieden.')],
 'Wereldwijd geteeld graan, met een lange teeltgeschiedenis in gematigde streken. In België en Nederland geteeld en soms tijdelijk verwilderd.',
 'https://en.wikipedia.org/wiki/Oat',
 [L('Emberiza citrinella','Graan',WINTER,'Kan bereikbare graankorrels benutten, bijvoorbeeld op stoppelvelden.'),L('Emberiza calandra','Graan',WINTER,'Kan achtergebleven korrels op open akkers zoeken.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/yellowhammer'])
add('Triticum aestivum','Tarwe','Common wheat','Gewas','Tarwe is een belangrijk akkergewas. Voor vogels zijn onder meer bereikbare restkorrels, akkerranden en de structuur van het omringende landschap van belang.',
 'Korrels ontwikkelen in een dichte aar aan de top van een rechte stengel.|De bladeren zijn smal, vlak en hebben bij de bladschede kleine oortjes.|De lengte van kafnaalden varieert sterk tussen rassen.',
 'Gerst heeft vaak opvallender lange kafnaalden en andere aaropbouw. Andere tarwesoorten en rassen vragen nauwkeuriger kenmerken.',
 [S('Voorjaar en zomer',[4,5,6,7],'De aar groeit en verandert geleidelijk van groen naar strogeel.'),S('Nazomer en winter',[8,9,10,11,12,1,2],'Restkorrels zijn vooral bruikbaar waar ze na de oogst bereikbaar blijven.')],
 'Een wereldwijd geteeld cultuurgewas. In België en Nederland vooral op akkers; winter- en zomerteelt en rassen bepalen de seizoensontwikkeling.',
 'https://en.wikipedia.org/wiki/Common_wheat',
 [L('Emberiza citrinella','Graan',WINTER,'Kan op stoppelvelden en andere geschikte plekken naar korrels zoeken.'),L('Passer domesticus','Graan',WINTER,'Kan beschikbare korrels in een gevarieerd agrarisch erf- of akkergebied benutten.'),L('Columba palumbus','Graan',WINTER,'Kan achtergebleven graankorrels op open grond eten.')],extra=['https://www.rspb.org.uk/birds-and-wildlife/yellowhammer'])

def build(root=ROOT):
    previous=json.loads((root/'Docs/Data/NaturePlantsCuratedV8.json').read_text())
    world=json.loads((root/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())
    birds={b['scientificName']:b for b in world}
    result=list(previous);audit=[]
    if len(ROWS)!=25:raise ValueError('Expected exactly 25 new plants')
    for i,entry in enumerate(ROWS):
        plant_id='nature:'+entry['latin'].lower().replace(' ','-')
        atlas='nature-v9-atlas-'+str(i//2+1).zfill(2)
        y=(i%2)/2
        regions={role:dict(x=column/3,y=y,width=1/3,height=1/2) for column,role in enumerate(['leaf','dynamic','study'])}
        sources=[dict(title=('Woodland Trust' if 'woodlandtrust' in entry['source'] else 'Flora van Nederland' if 'floravannederland' in entry['source'] else 'RHS' if 'rhs.org.uk' in entry['source'] else 'Garden Organic' if 'gardenorganic' in entry['source'] else 'Wikipedia' if 'wikipedia.org' in entry['source'] else 'The Wildlife Trusts')+' · '+entry['english'],url=entry['source'])]
        for url in entry['extra']:sources.append(dict(title='Aanvullende soortinformatie',url=url))
        relations=[];evidence=[]
        for link in entry['links']:
            if link['latin'] not in birds:raise ValueError('Unknown bird scientific name: '+link['latin'])
            b=birds[link['latin']]
            relations.append(dict(speciesID=b['id'],kind=link['kind'],months=link['months'],detail=link['detail']))
            evidence.append(dict(speciesID=b['id'],scientificName=link['latin'],kind=link['kind'],evidenceLevel=link['evidence']))
        result.append(dict(id=plant_id,dutchName=entry['dutch'],englishName=entry['english'],scientificName=entry['latin'],aliases={'Sorbus aria':['Aria edulis'],'Malus domestica':['Malus × domestica']}.get(entry['latin'],[]),category=entry['category'],summary=entry['summary'],recognition=entry['tips'],confusion=entry['confusion'],seasons=entry['seasons'],relations=relations,sources=sources,distributionSummary=entry['distribution'],artworkAtlas=atlas,artworkRegions=regions))
        audit.append(dict(id=plant_id,scientificName=entry['latin'],sources=sources,relations=evidence,reviewMethod='manual reading of plant profiles, botanical descriptions and selected bird profiles; contextual associations are conditional, not exclusive feeding claims',independentBotanicalReview=False))
    if len({p['id'] for p in result})!=len(result):raise ValueError('Duplicate plant IDs')
    report=dict(addedPlants=25,totalPlants=len(result),addedBirdLinks=sum(len(p['relations']) for p in result[len(previous):]),totalBirdLinks=sum(len(p['relations']) for p in result),plants=audit,notes=['Original 55 entries are retained exactly.','Species-explicit refers to the source naming the bird or its unambiguous common name. Ecological-context links are manually curated conditional habitat/foraging associations, not observed records or claims of exclusive host use.','No links inferred automatically from the broad EltonTraits food classes.','Texts are original Dutch summaries; no external photos or illustrations are copied.'])
    return result,report

def main():
    result,report=build()
    (ROOT/'BirdingCompanion/Resources/NatureElements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'Docs/NaturePlantExpansionV9_20261229.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ['plants','notes']})

if __name__=='__main__':main()
