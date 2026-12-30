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
WIKI="https://en.wikipedia.org/wiki/"


add('Aesculus hippocastanum','Witte paardenkastanje','Horse chestnut','Boom','De witte paardenkastanje vormt een brede kroon met grote handvormige bladeren. In een groene omgeving biedt de boom vooral beschutting, takstructuur en blad waar insecteneters kunnen zoeken.',
 'Een blad bestaat meestal uit vijf tot zeven getande deelblaadjes die op één punt samenkomen.|Witte tot roomkleurige bloempluimen staan rechtop als kaarsen.|De groene vruchtbolster heeft verspreide stekels en bevat glanzende bruine kastanjes.',
 'Tamme kastanje heeft enkelvoudige lange bladeren en dicht bestekelde bolsters. Rode paardenkastanjes en andere sierhybriden kunnen erop lijken.',
 [S('Voorjaar en zomer',[4,5,6,7],'De bloei valt op boven het jonge blad; de kroon biedt vogels dekking en foerageerruimte.'),S('Najaar',[9,10,11],'De kastanjes vallen en het blad verkleurt; de stevige takken blijven zitplaatsen bieden.')],
 'Oorspronkelijk uit delen van de Balkan; in België en Nederland veel aangeplant in parken, lanen en grote tuinen.','',
 [L('Parus major','Insecten',GROW,'Kan in een gevarieerde groene omgeving blad en twijgen op ongewervelden afzoeken.'),L('Columba palumbus','Nestplaats',[3,4,5,6,7,8,9],'Kan een voldoende dichte en geschikte kroon als nestplaats benutten.')])
add('Platanus × hispanica','Gewone plataan','London plane','Boom','Gewone plataan is een veel aangeplante stadsboom met afschilferende schors. Grote oude bomen kunnen in geschikte omstandigheden holtes en een uitgebreid takkenstelsel bieden.',
 'De schors laat platen los, waardoor lichte en donkere vlekken ontstaan.|Grote handvormig gelobde bladeren staan verspreid aan de twijgen.|Ronde vruchtbolletjes hangen aan lange stelen, vaak met twee bij elkaar.',
 'Esdoorns hebben tegenoverstaande bladeren en gevleugelde vruchten. Verschillende plataansoorten en hybriden kunnen moeilijk te onderscheiden zijn.',
 [S('Voorjaar en zomer',[4,5,6,7],'De grote bladeren vormen een beschutte kroon in straten en parken.'),S('Herfst en winter',[10,11,12,1,2],'De afschilferende stam en hangende vruchtbollen blijven herkenbaar aan de kale boom.')],
 'Een cultuurhybride van westerse en oosterse plataan, wereldwijd als stads- en parkboom aangeplant. In de Lage Landen vooral in bebouwd gebied.','',
 [L('Psittacula krameri','Boomholtes',ALL,'Kan geschikte holtes in oudere stadsbomen gebruiken; niet elke plataan heeft bruikbare holtes.'),L('Parus major','Insecten',GROW,'Kan blad en takken op ongewervelden afzoeken in een gevarieerde stadsomgeving.')])
add('Juglans regia','Okkernoot','Common walnut','Boom','Okkernoot draagt grote samengestelde bladeren en walnoten in groene vruchtomhulsels. Kraaiachtigen kunnen de rijpe noten benutten en soms verplaatsen.',
 'Geveerde bladeren dragen meestal vijf tot negen vrij grote deelblaadjes.|De deelblaadjes hebben meestal een gave of slechts zwak getande rand.|Een groene, vrij gladde buitenlaag omgeeft de harde geribde walnoot.',
 'Zwarte walnoot heeft doorgaans veel meer en sterker getande deelblaadjes. Kijk naar het hele samengestelde blad en de vrucht.',
 [S('Voorjaar en zomer',[4,5,6,7],'De grote bladeren lopen uit en jonge groene vruchten groeien aan de boom.'),S('Najaar',[9,10,11],'Rijpe walnoten vallen uit hun buitenste omhulsel en kunnen vogels aantrekken.')],
 'Al zeer lang geteeld vanuit een oorspronkelijk verspreidingsgebied in delen van Europa en Azië. In België en Nederland aangeplant en soms verwilderd.','',
 [L('Corvus corone','Noten',[9,10,11,12],'Kan rijpe walnoten verzamelen en openen.'),L('Corvus frugilegus','Noten',[9,10,11,12],'Kan beschikbare walnoten op de grond zoeken en meenemen.')])
add('Picea sitchensis','Sitkaspar','Sitka spruce','Boom','Sitkaspar is een hoge, groenblijvende naaldboom uit westelijk Noord-Amerika. In geschikt naaldbos bieden de fijne takken insecteneters foerageerruimte en kunnen kegels zaadeters aantrekken.',
 'Stijve, scherpe naalden staan afzonderlijk rondom de twijg en kunnen prikken.|De onderkant van de naalden heeft bleke banden.|Vrij kleine hangende kegels hebben dunne, wat golvende schubben.',
 'Fijnspar en andere sparren lijken erop. Voor zekere herkenning zijn naalden, twijgen en kegels samen nodig.',
 [S('Voorjaar en zomer',[4,5,6,7],'Jonge scheuten groeien uit en kleine ongewervelden leven tussen de naalden.'),S('Najaar en winter',WINTER,'De groenblijvende kroon geeft dekking en beschikbare kegelzaden kunnen vogels aantrekken.')],
 'Van nature langs de westkust van Noord-Amerika. In de Lage Landen aangeplant als bosboom en in grotere parken.','',
 [L('Regulus regulus','Insecten',ALL,'Kan kleine ongewervelden tussen naalden en fijne takjes zoeken.'),L('Loxia curvirostra','Kegelzaden',ALL,'Kan bij een geschikt zaadaanbod kegels openen om de zaden te eten.')])
add('Pinus mugo','Bergden','Mountain pine','Struik of boom','Bergden groeit van nature in Europese berggebieden en wordt ook als sierden geplant. De dichte naaldstructuur geeft dekking; de kegels kunnen bij een gunstig aanbod voedsel leveren.',
 'Korte tot middellange donkergroene naalden staan in paren.|De groei is vaak laag, breed en meerstammig, maar verschilt sterk tussen vormen.|Vrij kleine eivormige kegels dragen verdikte schubben.',
 'Zwarte den heeft meestal langere naalden. Cultivars en verwante bergdennen kunnen sterk in grootte en vorm verschillen.',
 [S('Voorjaar en zomer',[4,5,6,7],'Nieuwe kaarsachtige scheuten en jonge kegels verschijnen tussen de naalden.'),S('Najaar en winter',WINTER,'De dichte kroon blijft groen en kan vogels dekking geven.')],
 'Van nature in gebergten van midden- en Zuid-Europa. In België en Nederland vooral aangeplant in tuinen, parken en soms duingebieden.','',
 [L('Periparus ater','Zaden en insecten',ALL,'Kan in geschikt naaldrijk terrein naalden, twijgen en beschikbare kegels afzoeken.'),L('Loxia curvirostra','Kegelzaden',ALL,'Kan geschikte dennenkegels benutten wanneer het zaadaanbod gunstig is.')])
add('Prunus serotina','Amerikaanse vogelkers','Black cherry','Boom of struik','Amerikaanse vogelkers heeft hangende witte bloemtrossen en later donkere steenvruchten. Vogels kunnen de vruchten verspreiden. De soort kan in Europese bossen sterk uitbreiden.',
 'Langwerpige, glanzende bladeren hebben een fijn gezaagde rand.|Witte bloemen staan in lange smalle trossen die meestal na het uitlopen van het blad verschijnen.|Kleine vruchten kleuren van rood naar donkerpaars of zwart.',
 'Gewone vogelkers bloeit doorgaans eerder en heeft andere bladeren en knoppen. Ook laurierkers heeft bloemtrossen, maar veel dikkere groenblijvende bladeren.',
 [S('Voorjaar en zomer',[5,6,7],'Witte bloemtrossen verschijnen aan de bebladerde takken.'),S('Nazomer en herfst',[8,9,10],'Donkere vruchten kunnen door vogels worden gegeten en verspreid.')],
 'Van nature in Noord-Amerika. In de Lage Landen ingevoerd en op veel plaatsen ingeburgerd, vooral op zandige bosbodems.','',
 [L('Sturnus vulgaris','Vruchten',[8,9,10],'Kan rijpe vruchten van Amerikaanse vogelkers eten.'),L('Turdus merula','Vruchten',[8,9,10],'Kan rijpe steenvruchten eten en de pitten verspreiden.'),L('Sylvia atricapilla','Vruchten',[8,9,10],'Kan kleine rijpe vruchten in struikrijke bosranden benutten.')])
add('Prunus laurocerasus','Laurierkers','Cherry laurel','Struik','Laurierkers vormt een dichte, groenblijvende struik met grote glanzende bladeren. Hoge, weinig gesnoeide struiken kunnen dekking, neststructuur en seizoensvruchten bieden.',
 'Grote leerachtige bladeren zijn wintergroen en glanzen sterk.|Kleine witte bloemen staan in opgerichte trossen.|Kleine steenvruchten kleuren bij rijping donker tot zwart.',
 'Echte laurier heeft andere bloemen en vruchten. Verschillende laurierkerscultivars verschillen in bladgrootte en groeiwijze.',
 [S('Voorjaar en zomer',[4,5,6,7],'Bloemtrossen verschijnen en de dichte kroon kan dekking geven.'),S('Nazomer en winter',[8,9,10,11,12,1,2],'Vruchten rijpen waar de struik mag bloeien; de bladeren blijven groen.')],
 'Oorspronkelijk uit delen van Zuidoost-Europa en westelijk Azië. In België en Nederland veel aangeplant en plaatselijk verwilderd.','',
 [L('Turdus merula','Vruchten en dekking',[8,9,10],'Kan rijpe vruchten eten en een dichte struik als dekking gebruiken.'),L('Erithacus rubecula','Beschutting',ALL,'Kan in een groene, dichte struiklaag en het strooisel eronder beschutting vinden.')])
add('Cotoneaster horizontalis','Vlakke dwergmispel','Wall cotoneaster','Struik','Vlakke dwergmispel vormt een laag, breed patroon van twijgen met kleine bladeren. De rode vruchten kunnen in het najaar en de winter door vogels worden benut.',
 'De twijgen vertakken vaak in een vlak visgraatpatroon.|Kleine, ronde tot ovale blaadjes staan dicht langs de takken.|Felrode kleine appelachtige vruchten dragen een zichtbaar kelkrestje.',
 'Er bestaan veel dwergmispelsoorten en tuinhybriden. Het vlakke takpatroon helpt, maar niet iedere tuinplant is deze soort.',
 [S('Voorjaar en zomer',[5,6,7],'Kleine roze bloemen verschijnen langs de fijne twijgen.'),S('Najaar en winter',WINTER,'Rode vruchten vallen op tussen de kleine bladeren of aan kale takjes.')],
 'Oorspronkelijk uit delen van Azië. In de Lage Landen veel als sierstruik aangeplant en plaatselijk verwilderd.','',
 [L('Turdus merula','Vruchten',WINTER,'Kan rijpe kleine vruchten van de takken plukken.'),L('Turdus iliacus','Vruchten',WINTER,'Kan bij een goed vruchtaanbod op dwergmispels foerageren.')])
add('Berberis vulgaris','Zuurbes','Common barberry','Struik','Zuurbes is een doornige struik met kleine geelachtige bloemen en langwerpige rode bessen. De combinatie van dichte takken en seizoensvruchten kan vogels aantrekken.',
 'Kleine omgekeerd eironde bladeren staan vaak in bundeltjes aan korte scheuten.|Aan de takken zitten vaak driedelige doorns.|Gele bloemen en later langwerpige rode bessen hangen in trosjes.',
 'Veel sierberberissen zijn andere soorten of cultivars, soms met paars blad. Bekijk blad, doorns en vruchtvorm samen.',
 [S('Voorjaar en zomer',[5,6,7],'Gele bloemtrosjes verschijnen tussen de jonge bladeren.'),S('Najaar en winter',WINTER,'Rode bessen kunnen lang zichtbaar blijven; doornige takken bieden dekking.')],
 'Europa en delen van westelijk Azië. In de Lage Landen zeldzaam van nature en daarnaast aangeplant of verwilderd.','',
 [L('Turdus merula','Vruchten',WINTER,'Kan rijpe bessen benutten wanneer die beschikbaar zijn.'),L('Erithacus rubecula','Beschutting',ALL,'Kan onder en tussen dichte struiken naar ongewervelden zoeken en schuilen.')])
add('Pyracantha coccinea','Vuurdoorn','Scarlet firethorn','Struik','Vuurdoorn vormt een dichte doornige struik met opvallende vruchttrossen. Bij weinig snoei kan de struik vogels zowel dekking als een tijdelijk vruchtaanbod geven.',
 'Stevige doorns staan tussen kleine glanzende ovale bladeren.|Witte bloemen staan in compacte groepjes.|Rode tot oranjerode appelachtige vruchtjes staan dicht bijeen en hebben een kelkrestje.',
 'Tuinplanten zijn vaak cultivars of verwante vuurdoornsoorten; vruchtkleur alleen is geen zekere soortbepaling.',
 [S('Voorjaar en zomer',[5,6,7],'De witte bloei trekt insecten aan en vruchten beginnen te groeien.'),S('Najaar en winter',WINTER,'Vruchttrossen kunnen lijsters aantrekken, zolang er nog fruit overblijft.')],
 'Oorspronkelijk uit delen van Zuid-Europa en westelijk Azië. In België en Nederland vooral als sier- en haagstruik aangeplant.','',
 [L('Turdus merula','Vruchten',WINTER,'Kan rijpe vuurdoornvruchten eten.'),L('Passer domesticus','Beschutting',ALL,'Kan een voldoende dichte, doornige struik als veilige dekking of rustplek gebruiken.')])
add('Rosa arvensis','Bosroos','Field rose','Klimmende struik','Bosroos groeit met lange, vaak kruipende of klimmende takken langs bosranden en hagen. De takstructuur en later de kleine bottels kunnen vogels helpen.',
 'Geveerde bladeren dragen meestal vijf tot zeven getande deelblaadjes.|Witte bloemen hebben in het midden een opvallend zuiltje van vergroeide stijlen.|Lange stekelige takken dragen later kleine rode bottels.',
 'Hondsroos en andere wilde rozen lijken erop. De witte bloemen met hun stijlenzuiltje geven een belangrijk herkenningspunt.',
 [S('Lente en zomer',[6,7,8],'De lange takken bloeien wit in hagen en lichte bosranden.'),S('Najaar en winter',WINTER,'Kleine bottels en dichte ranken blijven onderdeel van het struweel.')],
 'Vooral westelijk en midden-Europa. In België en Nederland plaatselijk inheems in hagen en bosranden, vooral op rijkere bodem.','',
 [L('Turdus merula','Bottels',WINTER,'Kan zachte, rijpe bottels benutten wanneer die bereikbaar zijn.'),L('Curruca communis','Struweel',[4,5,6,7,8],'Kan een gevarieerde rand met doornige, lage struiken als dekking en foerageergebied gebruiken.')])
add('Rubus laciniatus','Peterseliebraam','Cutleaf blackberry','Struik','Peterseliebraam valt op door de diep ingesneden deelblaadjes. Net als andere bramen kan de struik met bloemen, vruchten en dichte takken bijdragen aan een gevarieerde ruigte.',
 'De deelblaadjes zijn opvallend diep ingesneden en fijn gelobd.|Lange stekelige takken groeien boogvormig en kunnen doorwortelen.|De rijpe verzamelvruchten zijn donkerpaars tot zwart.',
 'Bramen vormen een ingewikkelde groep. De diep ingesneden bladeren zijn kenmerkend, maar verwante tuin- en verwilderde vormen komen voor.',
 [S('Voorjaar en zomer',[5,6,7],'Bloemen trekken insecten en jonge scheuten vormen dekking.'),S('Nazomer en herfst',[8,9,10],'Zachte donkere bramen rijpen tussen de stekelige ranken.')],
 'Van oude cultuur- en verwilderde oorsprong; in verschillende gematigde streken ingeburgerd. In de Lage Landen lokaal in tuinen en ruigten.','',
 [L('Turdus merula','Vruchten',[8,9,10],'Kan rijpe bramen eten en zaden verspreiden.'),L('Sylvia atricapilla','Vruchten en dekking',[8,9,10],'Kan zachte vruchten benutten en tussen dichte ranken schuilen.')])
add('Clematis vitalba','Bosrank','Old man\'s beard','Klimplant','Bosrank klimt met houtige stengels door struiken en bomen. De ranken geven structuur en dekking, terwijl kleine ongewervelden tussen het blad leven.',
 'Tegenoverstaande bladeren bestaan meestal uit drie tot vijf deelblaadjes.|Kleine roomwitte bloemen staan in losse groepen en hebben veel meeldraden.|Vruchtjes dragen lange, pluizige uitgroeisels die samen zilverige bollen vormen.',
 'Sierclematissen kunnen heel andere grote bloemen hebben. De houtige klimmende groei en pluizige vruchten helpen bij de herkenning.',
 [S('Zomer',[6,7,8],'Klimmende scheuten en roomwitte bloemen bedekken delen van de bosrand.'),S('Najaar en winter',WINTER,'De zilverige vruchtpluizen vallen op tussen de houtige ranken.')],
 'Grote delen van Europa en aangrenzende gebieden. In België en Nederland vooral op rijkere, vaak kalkhoudende bodem in hagen en bosranden.','',
 [L('Nannus troglodytes','Beschutting',ALL,'Kan dichte ranken en ondergroei gebruiken als dekking en foerageerplek.'),L('Erithacus rubecula','Insecten',ALL,'Kan in een gevarieerde struikrand onder en tussen ranken naar ongewervelden zoeken.')])
add('Humulus lupulus','Hop','Hop','Klimplant','Hop klimt ieder groeiseizoen met lange stengels door ruigten en struiken. De bladmassa en de omringende vegetatie geven insecteneters dekking en foerageerruimte.',
 'Tegenoverstaande ruwe bladeren zijn meestal drie- tot vijflobbig met een getande rand.|Lange ruwe stengels winden zich om steunpunten.|Vrouwelijke planten dragen kenmerkende bleekgroene hopbellen.',
 'Druif en bosrank hebben andere bladstand en bloemen of vruchten. Niet elke hopplant draagt bellen: mannelijke en vrouwelijke planten verschillen.',
 [S('Voorjaar en zomer',[4,5,6,7],'Lange scheuten klimmen snel door struiken en hoge kruiden.'),S('Nazomer en herfst',[8,9,10],'Hopbellen ontwikkelen zich aan vrouwelijke planten; de bovengrondse stengels sterven later af.')],
 'Gematigde streken van het noordelijk halfrond. In België en Nederland op vochtige voedselrijke plekken in bosranden, hagen en oeverruigten.','',
 [L('Sylvia atricapilla','Beschutting',[4,5,6,7,8,9],'Kan dichte, gemengde rankenvegetatie in bosranden als dekking gebruiken.'),L('Nannus troglodytes','Insecten',[4,5,6,7,8,9],'Kan tussen lage ranken en hoge kruiden kleine ongewervelden zoeken.')])
add('Solanum dulcamara','Bitterzoet','Bittersweet nightshade','Klimmende struik','Bitterzoet groeit met soepele, deels houtige stengels door vochtige ruigten en struiken. Rode bessen kunnen vogels aantrekken; het is geen eetbare bessenplant voor mensen.',
 'Bladeren zijn eirond tot langwerpig en hebben soms twee kleine voetlobben.|Paarse bloemen hebben teruggeslagen kroonbladen en een geel kegeltje van meeldraden.|Rijpe bessen zijn rood, langwerpig tot ovaal en hangen in kleine groepjes.',
 'Zwarte nachtschade heeft gewoonlijk witte bloemen en donkere rijpe vruchten. Beoordeel bloem en vrucht samen.',
 [S('Lente en zomer',[5,6,7,8],'Paarse bloemen verschijnen aan klimmende of overhangende stengels.'),S('Nazomer en herfst',[8,9,10],'Felrode bessen rijpen tussen de bladeren.')],
 'Europa, noordelijk Afrika en grote delen van Azië, elders ingevoerd. In België en Nederland algemeen in vochtige ruigten, hagen en oevers.','',
 [L('Sylvia atricapilla','Vruchten',[8,9,10],'Kan rijpe kleine bessen in een gevarieerde oever- of struikrand eten.'),L('Turdus merula','Vruchten',[8,9,10],'Kan beschikbare rijpe bessen van de stengels plukken.')])
add('Typha latifolia','Grote lisdodde','Broadleaf cattail','Oeverplant','Grote lisdodde vormt hoge dichte groepen langs stilstaand of langzaam stromend water. Vogels kunnen de stengels, zaden en insectenrijke oeverzone benutten.',
 'Brede, lange lintvormige bladeren groeien vanuit de voet.|De bloeistengel draagt een dikke bruine vrouwelijke aar met daarboven het mannelijke deel.|Tussen het mannelijke en vrouwelijke deel zit meestal weinig of geen duidelijke opening.',
 'Kleine lisdodde heeft doorgaans smallere bladeren en een duidelijke ruimte tussen beide aargedeelten. Kruisingen kunnen het onderscheid bemoeilijken.',
 [S('Lente en zomer',[5,6,7,8],'Dichte bladeren en bloeiaren vormen een hoge oeverstructuur.'),S('Herfst en winter',WINTER,'Bruine aren vallen uiteen in zaadpluis; oude stengels blijven dekking geven.')],
 'Wijdverspreid in gematigde en warmere streken. In België en Nederland algemeen langs voedselrijk zoet water.','',
 [L('Panurus biarmicus','Zaden',WINTER,'Kan in geschikt riet- en lisdoddenmoeras kleine zaden uit rijpe aren zoeken.'),L('Acrocephalus scirpaceus','Oevervegetatie',[4,5,6,7,8],'Kan in een gemengde hoge oevervegetatie naar ongewervelden zoeken; riet is vaak een belangrijk onderdeel.')])
add('Typha angustifolia','Kleine lisdodde','Narrowleaf cattail','Oeverplant','Kleine lisdodde groeit in hoge groepen met smalle bladeren. De lisdoddenzone kan samen met riet en andere waterplanten foerageerruimte en dekking voor vogels vormen.',
 'De bladeren zijn meestal smaller dan bij grote lisdodde.|De bruine vrouwelijke aar is vaak slanker.|Tussen het mannelijke en vrouwelijke bloeideel zit gewoonlijk een duidelijk stukje kale stengel.',
 'Grote lisdodde en kruisingen kunnen erop lijken. Bladbreedte alleen is onvoldoende; bekijk ook de opbouw van de aar.',
 [S('Lente en zomer',[5,6,7,8],'Smalle bladeren en lange stengels bouwen een dichte oevervegetatie op.'),S('Herfst en winter',WINTER,'Oude aren en stengels blijven staan waar de oever niet volledig wordt gemaaid.')],
 'Wijdverspreid op het noordelijk halfrond en in andere streken. In de Lage Landen langs zoet en soms zwak brak water.','',
 [L('Panurus biarmicus','Zaden',WINTER,'Kan rijpe lisdoddenaren afzoeken naar kleine zaden in geschikt moerashabitat.'),L('Schoeniclus schoeniclus','Beschutting',ALL,'Kan een gemengde moerasrand met hoge stengels als dekking en foerageergebied gebruiken.')])
add('Phalaris arundinacea','Rietgras','Reed canary-grass','Gras','Rietgras vormt hoge groene groepen op vochtige, voedselrijke plekken. De waarde voor vogels zit vooral in de oeverstructuur en de ongewervelden tussen het gras.',
 'Vrij brede vlakke bladeren staan langs stevige stengels.|Het tongetje op de overgang naar de bladschede is vliezig.|De bloeipluim is compact en spreidt zich tijdens de bloei wat uit.',
 'Riet heeft een ander tongetje en een veel lossere pluim. Verschillende hoge grassen lijken oppervlakkig op rietgras.',
 [S('Lente en zomer',[5,6,7,8],'Hoge bladstengels en bloeipluimen ontwikkelen zich langs vochtige randen.'),S('Herfst en winter',[9,10,11,12,1,2],'Oude stengels houden de ruigte gevarieerd waar niet alles wordt gemaaid.')],
 'Wijdverspreid in gematigde delen van het noordelijk halfrond. In België en Nederland langs water en op vochtige ruige graslanden.','',
 [L('Acrocephalus schoenobaenus','Oeverruigte',[4,5,6,7,8],'Kan in een gevarieerde oeverzone met hoge grassen naar ongewervelden zoeken.'),L('Schoeniclus schoeniclus','Dekking',ALL,'Kan een afwisselende vochtige gras- en kruidenrand als dekking benutten.')])
add('Calamagrostis epigejos','Duinriet','Wood small-reed','Gras','Duinriet vormt hoge, vaak dichte grasgroepen in duinen en ruigten. Vogels hebben vooral baat bij afwisseling met open plekken en andere vegetatie; een gesloten grasmat is niet voor elke soort geschikt.',
 'Vrij brede grijsgroene bladeren staan aan stijve stengels.|De bloeiwijze is een grote, vrij dichte pluim die later stroachtig wordt.|Ondergrondse uitlopers kunnen uitgestrekte groepen vormen.',
 'Andere struisrietgrassen lijken erop. Voor een zekere naam zijn aartjes, tongetje en beharing belangrijk.',
 [S('Lente en zomer',[5,6,7,8],'Hoge pluimen en bladeren groeien boven de lagere vegetatie uit.'),S('Herfst en winter',WINTER,'Strogele stengels blijven als structuur en mogelijke zitplaatsen aanwezig.')],
 'Europa en grote delen van Azië, elders ingevoerd. In de Lage Landen algemeen in duinen, kapvlakten, bermen en ruigten.','',
 [L('Saxicola rubicola','Uitkijkplaats',[3,4,5,6,7,8,9],'Kan boven de vegetatie uitstekende stengels als uitkijkpost gebruiken in open, gevarieerd terrein.'),L('Anthus pratensis','Foerageergebied',[3,4,5,6,7,8,9],'Kan open plekken tussen graspollen gebruiken om ongewervelden te zoeken; te dichte vegetatie is minder geschikt.')])
add('Juncus effusus','Pitrus','Soft rush','Rus','Pitrus groeit in dichte pollen op vochtige bodem. In een mozaïek van gras, rus en open plekken kan de vegetatie vogels dekking en foerageerruimte geven.',
 'Gladde, ronde groene stengels groeien in dichte pollen.|Een losse bruine bloeiwijze lijkt zijdelings uit de stengel te komen.|Het binnenste van de stengel heeft aaneengesloten zacht wit merg.',
 'Biezenknoppen hebben een compactere bloeiwijze; zeegroene rus heeft duidelijker geribde stengels en anders opgebouwd merg.',
 [S('Lente en zomer',[5,6,7,8],'Groene stengels en kleine bloeiwijzen verschijnen in de pollen.'),S('Herfst en winter',WINTER,'De pollen blijven structuur geven, vooral in extensief beheerd nat grasland.')],
 'Wijdverspreid in gematigde en andere vochtige streken. In België en Nederland algemeen op vochtige tot natte bodem.','',
 [L('Schoeniclus schoeniclus','Beschutting',ALL,'Kan lage, dichte pollen in een gevarieerde vochtige vegetatie als dekking benutten.'),L('Locustella naevia','Ruigte',[4,5,6,7,8],'Kan geschikt open terrein met een dichte lage kruiden- en pollenlaag gebruiken.')])
add('Carex acutiformis','Moeraszegge','Lesser pond-sedge','Zegge','Moeraszegge vormt hoge bladranden en dichte groepen in natte gebieden. Voor moerasvogels maakt zij deel uit van de structuur waarin kleine ongewervelden en dekking te vinden zijn.',
 'De vrij brede bladeren hebben een scherpe rand en zijn vaak blauwgroen.|Bloeistengels zijn duidelijk driekantig.|De bloeiwijze draagt bovenaan mannelijke en daaronder meerdere vrouwelijke aren.',
 'Oeverzegge en andere grote zeggen lijken sterk. Voor zekere herkenning zijn aren, vruchtzakjes en bladschedes van belang.',
 [S('Lente en zomer',[4,5,6,7],'Lange bladeren en afzonderlijke aren groeien boven de natte bodem uit.'),S('Herfst en winter',WINTER,'Oude bladeren en stengels vormen een beschutte lage moeraslaag.')],
 'Grote delen van Europa en aangrenzend Azië en noordelijk Afrika. In de Lage Landen in moerassen, natte bossen en langs water.','',
 [L('Acrocephalus schoenobaenus','Moerasvegetatie',[4,5,6,7,8],'Kan gemengde zeggen- en oevervegetatie gebruiken om ongewervelden te zoeken.'),L('Schoeniclus schoeniclus','Beschutting',ALL,'Kan een dichte maar gevarieerde moerasrand als dekking en foerageergebied benutten.')])
add('Rumex obtusifolius','Ridderzuring','Broad-leaved dock','Kruid','Ridderzuring heeft grote brede bladeren en hoge vruchtstengels. Waar de planten mogen uitrijpen, kunnen de zaden onderdeel zijn van het winterse voedselaanbod.',
 'Grote onderste bladeren hebben een vrij stompe top en vaak een hartvormige voet.|Kleine bloemen en vruchten staan in vertakte, later roodbruine pluimen.|De binnenste vruchtkleppen hebben duidelijke tandjes.',
 'Krulzuring heeft doorgaans smallere sterk gegolfde bladeren. Hybriden tussen zuringsoorten kunnen het onderscheid bemoeilijken.',
 [S('Lente en zomer',[5,6,7,8],'Grote bladeren en hoge bloemstengels groeien op voedselrijke grond.'),S('Herfst en winter',WINTER,'Oude vruchtstengels kunnen kleine zaden beschikbaar houden.')],
 'Oorspronkelijk vooral Europa en aangrenzende gebieden; wereldwijd verspreid. In België en Nederland algemeen in graslanden, bermen en ruigten.','',
 [L('Chloris chloris','Zaden',WINTER,'Kan beschikbare zuringzaden in zaadrijke randen benutten.'),L('Linaria cannabina','Zaden',WINTER,'Kan kleine zaden zoeken in een open vegetatie met uitrijpende kruiden.')])
add('Plantago major','Grote weegbree','Greater plantain','Kruid','Grote weegbree is een lage rozetplant van paden en andere vaak betreden plekken. Lange zaadaren kunnen kleine zaadeters voedsel bieden als ze blijven staan.',
 'Brede ovale bladeren hebben duidelijke sterke lengteribben.|De bladeren staan in een rozet aan de voet.|Lange smalle aren met kleine bloemen en vruchten staan op vrijwel bladloze stelen.',
 'Smalle weegbree heeft smallere bladeren en korte compacte hoofdjes. Ondersoorten van grote weegbree verschillen in blad- en zaadkenmerken.',
 [S('Voorjaar en zomer',[5,6,7,8],'Bloeiaren verschijnen boven de lage bladrozetten.'),S('Nazomer en herfst',[8,9,10],'De lange aren bevatten rijpende zaden, vooral waar niet kort wordt gemaaid.')],
 'Van nature in grote delen van Europa en Azië, wereldwijd verspreid. In België en Nederland algemeen langs paden, in grasvelden en op verstoorde bodem.','',
 [L('Chloris chloris','Zaden',[7,8,9,10],'Kan kleine rijpe weegbreezaden uit aren of van de grond eten.'),L('Carduelis carduelis','Zaden',[7,8,9,10],'Kan beschikbare kleine zaden in een gevarieerde kruidenvegetatie benutten.')])
add('Persicaria lapathifolia','Beklierde duizendknoop','Pale persicaria','Kruid','Beklierde duizendknoop groeit vaak op vochtige, voedselrijke open bodem. De kleine vruchtjes kunnen in natte randen tot het voedselaanbod van grondfoeragerende vogels behoren.',
 'Langwerpige bladeren hebben soms een donkere vlek en kunnen onderaan bleek behaard zijn.|Kleine witgroene tot roze bloemen staan in dichte aarachtige bloeiwijzen.|Bij de stengelknopen zit een vliezig kokertje; kleine klieren kunnen aan onderblad en bloeiwijze zichtbaar zijn.',
 'Perzikkruid en verwante duizendknopen lijken sterk. Kokertje, beharing en klieren moeten samen worden bekeken.',
 [S('Lente en zomer',[6,7,8],'De plant groeit snel op open vochtige grond en vormt dichte bloeiaren.'),S('Nazomer en herfst',[8,9,10],'Rijpende vruchtjes kunnen op de grond en in ondiepe natte randen terechtkomen.')],
 'Wijdverspreid op het noordelijk halfrond en elders ingevoerd. In de Lage Landen algemeen op vochtige omgewerkte grond, oevers en akkers.','',
 [L('Anas platyrhynchos','Zaden',[8,9,10,11],'Kan kleine plantenzaden op vochtige oevers of in ondiep water zoeken.'),L('Anas crecca','Zaden',[8,9,10,11,12],'Kan kleine zaden in geschikte ondiepe, natte vegetatieranden benutten.')])
add('Artemisia vulgaris','Bijvoet','Mugwort','Kruid','Bijvoet is een hoge ruigteplant met groene bladtoppen en een witte bladonderkant. Uitgerijpte vruchtstengels kunnen kleine zaadeters aantrekken in een afwisselende open ruigte.',
 'Diep ingesneden bladeren zijn bovenaan groen en onderaan opvallend witviltig.|De vertakte stengels zijn vaak roodbruin aangelopen.|Kleine onopvallende bloemhoofdjes staan in grote vertakte pluimen.',
 'Alsemsoorten verschillen onderling in blad, geur en beharing. Grote opvallende gele of witte bloemhoofdjes horen niet bij bijvoet.',
 [S('Lente en zomer',[6,7,8],'Hoge bladstengels en kleine bloemhoofdjes ontwikkelen zich in ruigten.'),S('Herfst en winter',WINTER,'Droge vruchtpluimen kunnen lang blijven staan en een zaadaanbod behouden.')],
 'Europa, Azië en noordelijk Afrika, elders ingevoerd. In België en Nederland algemeen in bermen, ruigten en op verstoorde grond.','',
 [L('Carduelis carduelis','Zaden',WINTER,'Kan kleine zaden zoeken op uitrijpende of droge ruigteplanten.'),L('Linaria cannabina','Zaden',WINTER,'Kan een open, zaadrijke kruidenrand gebruiken om kleine zaden te zoeken.')])

def build(root=ROOT):
    previous=json.loads((root/'Docs/Data/NaturePlantsCuratedV10.json').read_text())
    source_map=json.loads((root/'Docs/Data/NaturePlantSourcesV11.json').read_text())
    layout_path=root/'Docs/Data/NatureArtworkRegionsV11.json'
    layouts=json.loads(layout_path.read_text()) if layout_path.exists() else {}
    world=json.loads((root/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())
    birds={b['scientificName']:b for b in world}
    repair_specs=json.loads((root/'Docs/Data/NatureArtworkRepairsV11.json').read_text())
    repair_ids={p['id'] for p in repair_specs}
    result=[dict(p,artworkAtlas='nature-v11-'+p['id'].split(':')[1],artworkRegions=layouts[p['id']]) if p['id'] in repair_ids and p['id'] in layouts else dict(p) for p in previous];audit=[]
    if len(ROWS)!=25:raise ValueError('Expected exactly 25 new plants')
    bird_profiles = {'Regulus regulus':'goldcrest','Periparus ater':'coal-tit','Loxia curvirostra':'crossbill','Chloris chloris':'greenfinch','Turdus merula':'blackbird','Saxicola rubicola':'stonechat','Curruca communis':'whitethroat'}
    for i,entry in enumerate(ROWS):
        plant_id='nature:'+entry['latin'].lower().replace(' × ','-').replace(' ','-')
        atlas='nature-v11-'+plant_id.split(':')[1]
        regions={'leaf':dict(x=0,y=0,width=.5,height=.25),'dynamic':dict(x=0,y=.25,width=.5,height=.75),'study':dict(x=.5,y=0,width=.5,height=1)}
        entry=dict(entry,source=source_map[entry['latin']]['url'])
        regions=layouts.get(plant_id,regions)
        sources=[dict(title=('Woodland Trust' if 'woodlandtrust' in entry['source'] else 'Flora van Nederland' if 'floravannederland' in entry['source'] else 'RHS' if 'rhs.org.uk' in entry['source'] else 'Garden Organic' if 'gardenorganic' in entry['source'] else 'Wikipedia' if 'wikipedia.org' in entry['source'] else 'Botanische soortinformatie')+' · '+entry['english'],url=entry['source'])]
        for url in entry['extra']:sources.append(dict(title='Aanvullende soortinformatie',url=url))
        for slug in sorted({bird_profiles[link['latin']] for link in entry['links'] if link['latin'] in bird_profiles}):
            sources.append(dict(title='RSPB · '+slug.replace('-',' ').title(),url='https://www.rspb.org.uk/birds-and-wildlife/'+slug))
        relations=[];evidence=[]
        for link in entry['links']:
            if link['latin'] not in birds:raise ValueError('Unknown bird scientific name: '+link['latin'])
            b=birds[link['latin']]
            relations.append(dict(speciesID=b['id'],kind=link['kind'],months=link['months'],detail=link['detail']))
            evidence.append(dict(speciesID=b['id'],scientificName=link['latin'],kind=link['kind'],evidenceLevel=link['evidence']))
        result.append(dict(id=plant_id,dutchName=entry['dutch'],englishName=entry['english'],scientificName=entry['latin'],aliases={'Sorbus aria':['Aria edulis'],'Malus domestica':['Malus × domestica']}.get(entry['latin'],[]),category=entry['category'],summary=entry['summary'],recognition=entry['tips'],confusion=entry['confusion'],seasons=entry['seasons'],relations=relations,sources=sources,distributionSummary=entry['distribution'],artworkAtlas=atlas,artworkRegions=regions))
        audit.append(dict(id=plant_id,scientificName=entry['latin'],sources=sources,relations=evidence,reviewMethod='model curation using retrieved botanical descriptions and bird ecology profiles; all associations in this batch are conditional ecological context, not observed records or exclusive host claims',independentBotanicalReview=False))
    if len({p['id'] for p in result})!=len(result):raise ValueError('Duplicate plant IDs')
    report=dict(addedPlants=25,totalPlants=len(result),addedBirdLinks=sum(len(p['relations']) for p in result[len(previous):]),totalBirdLinks=sum(len(p['relations']) for p in result),plants=audit,repairedPlants=repair_specs,notes=['Original 105 entries retain IDs, descriptions and relations; the 29 named illustrations have new asset references and cutout regions.','Species-explicit refers to the source naming the bird or its unambiguous common name. Ecological-context links are manually curated conditional habitat/foraging associations, not observed records or claims of exclusive host use.','No links inferred automatically from the broad EltonTraits food classes.','Texts are original Dutch summaries; no external photos or illustrations are copied.'])
    return result,report

def main():
    result,report=build()
    (ROOT/'BirdingCompanion/Resources/NatureElements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'Docs/NaturePlantExpansionV11_20261230.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ['plants','notes','repairedPlants']})

if __name__=='__main__':main()
