"""Append 25 manually curated plant entries with stable IDs and audited links.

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
add('Castanea sativa','Tamme kastanje','Sweet chestnut','Boom','Een oude tamme kastanje combineert een brede kroon, insectenrijk blad en stevige noten. Oudere exemplaren kunnen holtes en dood hout bevatten.',
 'Lange, lancetvormige bladeren met scherpe, ver uit elkaar staande tanden.|Glanzende bruine kastanjes zitten in een bolster met zeer veel dunne stekels.|Oudere stammen hebben vaak diep gedraaide schorsgroeven.',
 'Paardenkastanje heeft handvormig samengestelde bladeren en veel minder dicht bestekelde bolsters.',
 [S('Zomer',[6,7,8],'De lange bloeiwijzen trekken insecten; tussen het blad leven rupsen.'),S('Najaar',[9,10,11],'De bolsters springen open. Noten op de grond kunnen verzamelaars aantrekken.')],
 'Van oorsprong uit delen van Zuid-Europa en West-Azië. In België en Nederland al lang aangeplant en plaatselijk verwilderd.',WT+'sweet-chestnut/',
 [L('Garrulus glandarius','Noten',[9,10,11],'Kan kastanjes verzamelen of meenemen; het aanbod wisselt sterk per boom en jaar.')])
add('Populus tremula','Ratelpopulier','European aspen','Boom','De beweeglijke bladeren verraden de ratelpopulier al bij weinig wind. Vooral oudere en afstervende bomen bieden insecten en geschikte plekken voor holenbroeders.',
 'Bij volwassen takken zijn de bladeren bijna rond, met grove afgeronde tanden.|De lange, zijdelings afgeplatte bladsteel laat het blad gemakkelijk trillen.|Jonge schors is glad en grijsgroen; oudere stammen krijgen donkere groeven.',
 'Jonge wortelopslag kan veel grotere, anders gevormde bladeren dragen. Andere populieren en hybriden kunnen erop lijken.',
 [S('Voorjaar en zomer',[3,4,5,6,7],'Katjes verschijnen vroeg; later zoeken insecteneters tussen het blad.'),S('Door het jaar',ALL,'Dood hout en bestaande holtes kunnen ook buiten de groeiperiode waardevol zijn.')],
 'Wijdverspreid in Europa en delen van Azië. In België en Nederland inheems op uiteenlopende bos- en heidestandplaatsen.',WT+'aspen/',
 [L('Dendrocopos major','Holtes',ALL,'Kan geschikte oudere of zachtere stammen gebruiken om een nestholte te hakken.'),L('Cyanistes caeruleus','Insecten',GROW,'Kan kleine ongewervelden zoeken in de kroon; dit is geen exclusieve voorkeur voor ratelpopulier.')])
add('Populus nigra','Zwarte populier','Black poplar','Boom','Deze boom hoort van nature bij rivierlandschappen. Oude populieren kunnen waardevol zijn door hun grote kroon, ruwe schors, dood hout en holtes.',
 'Driehoekige tot ruitvormige, toegespitste bladeren met een fijn getande rand.|Een volwassen natuurlijke kroon is breed en onregelmatig.|Oude schors is donker en diep gegroefd; aan de stam kunnen knobbels zitten.',
 'Veel aangeplante populieren zijn hybriden. De smalle Italiaanse populier is een cultuurvorm, geen model voor elke zwarte populier.',
 [S('Voorjaar',[3,4,5],'Katjes en later pluizige zaden vallen op; de bladeren lopen geleidelijk uit.'),S('Zomer en najaar',[6,7,8,9,10],'De kroon biedt insecten; in oude bomen kunnen holtes en dood hout ontstaan.')],
 'Een Europese en West-Aziatische rivierboom. In België en Nederland zeldzaam in oorspronkelijke vorm; aanplant en kruisingen zijn veel algemener.',WT+'black-poplar/',
 [L('Dendrocopos major','Oudere bomen',ALL,'Kan foerageren en holtes maken in geschikte oudere populieren.'),L('Columba oenas','Holtes',GROW,'Kan een voldoende ruime bestaande holte in een oude populier benutten.')])
add('Salix alba','Schietwilg','White willow','Boom','Schietwilg groeit vaak langs water. De boom kan uitgroeien tot een grote wilg of als knotboom worden beheerd; juist oude knotbomen kunnen veel holtes bevatten.',
 'Smalle, langwerpige bladeren met fijne tanden en een zilverig behaarde onderkant.|Jonge twijgen zijn slank; de kroon kan los en breed worden.|Oude knotvormen hebben een dikke stam met een krans van uitlopende takken.',
 'Wilgen kruisen gemakkelijk. Bladvorm en beharing moeten samen bekeken worden; een knotvorm alleen bewijst de soort niet.',
 [S('Voorjaar',[3,4,5],'De katjes leveren vroeg pollen en nectar voor insecten.'),S('Zomer en winter',[6,7,8,12,1,2],'Blad en schors dragen ongewervelden; oude holtes blijven het hele jaar bruikbaar.')],
 'Inheems in grote delen van Europa en West-Azië. In de Lage Landen veel langs rivieren, sloten en andere vochtige plekken, vaak aangeplant of geknot.',WT+'white-willow/',
 [L('Athene noctua','Holtes',ALL,'Kan geschikte ruime holtes in oude knotwilgen gebruiken; niet elke knotboom biedt een bruikbare nestplek.'),L('Cyanistes caeruleus','Insecten',GROW,'Kan tussen wilgenblad en twijgen naar kleine ongewervelden zoeken.')])
add('Betula pubescens','Zachte berk','Downy birch','Boom','De zachte berk komt goed tot zijn recht op vochtige, vaak voedselarme bodem. De kleine zaden en insecten op blad en twijgen trekken verschillende vogels.',
 'Jonge twijgen en bladstelen zijn zacht behaard.|Bladeren zijn eirond met een relatief afgeronde voet en een getande rand.|De takken hangen meestal minder sterk dan bij ruwe berk.',
 'Ruwe berk heeft doorgaans kale, wrattige jonge twijgen. Kruisingen maken het onderscheid soms moeilijk.',
 [S('Voorjaar en zomer',[4,5,6,7],'Katjes en jong blad verschijnen; op het blad leven veel kleine insecten.'),S('Najaar en winter',WINTER,'Kleine zaden kunnen in de kroon of onder de boom worden gezocht.')],
 'Grote delen van Europa en noordelijk Azië. In België en Nederland vooral op vochtige heide-, veen- en bosbodems.',WT+'downy-birch/',
 [L('Spinus spinus','Zaden',WINTER,'Zoekt kleine berkenzaden tussen de katjes.',True),L('Acanthis flammea','Zaden',WINTER,'Kan zich aan berkenzaad voeden, ook hangend aan dunne takken.',True),L('Chloris chloris','Zaden',WINTER,'Kan berkenzaden eten wanneer die beschikbaar zijn.',True)])
add('Tilia platyphyllos','Zomerlinde','Large-leaved lime','Boom','Bloeiende zomerlindes trekken veel insecten. Op het blad leven ook bladluizen, terwijl oude bomen schuilplaatsen en soms nestholtes bieden.',
 'Grote hartvormige, getande bladeren met een lange punt en scheve bladvoet.|De bladonderkant heeft vaak zachte lichte haren, vooral bij de nerven.|Vruchtjes hangen met een lang smal schutblad aan de tak.',
 'Winterlinde heeft gemiddeld kleinere bladeren en vaak bruinige haartoefjes in de nerfoksels; aangeplante lindes zijn geregeld hybriden.',
 [S('Voorjaar en zomer',[4,5,6,7],'Insecteneters zoeken in de kroon; de bloei trekt veel bestuivers.'),S('Najaar en winter',WINTER,'Vruchtjes en blad vallen; oude holtes en ruwe schors blijven waardevol.')],
 'Van nature in delen van Midden- en Zuid-Europa. In België en Nederland plaatselijk inheems, maar veel vaker aangeplant.',WT+'large-leaved-lime/',
 [L('Cyanistes caeruleus','Insecten',GROW,'Kan bladluizen, rupsen en andere kleine ongewervelden in lindekronen zoeken.'),L('Parus major','Insecten',GROW,'Kan de insectenrijke kroon als foerageerplek benutten.')])
add('Ulmus glabra','Ruwe iep','Wych elm','Boom','De ruwe iep levert vroeg rijpende zaden en draagt insecten op zijn bladeren. Oude iepen kunnen daarnaast holtes en dood hout bevatten.',
 'Grote ruwe bladeren met dubbele tanden en een duidelijk scheve bladvoet.|De bladpunt is vaak lang en plots toegespitst.|De ronde, gevleugelde zaden verschijnen vroeg en bevatten één zaadje.',
 'Andere iepen en kruisingen lijken sterk op deze soort. Kijk ook naar beharing, twijgen en de positie van het zaad in het vleugeltje.',
 [S('Voorjaar',[3,4,5],'Bloemen en daarna gevleugelde zaden verschijnen vroeg in het jaar.'),S('Zomer',[6,7,8],'Rupsen en andere kleine ongewervelden gebruiken het blad.')],
 'Europa tot westelijk Azië, vooral op rijkere bodems. In de Lage Landen inheems en aangeplant; iepenziekte heeft veel oude bomen doen verdwijnen.',WT+'wych-elm/',
 [L('Pyrrhula pyrrhula','Zaden',[4,5,6],'Kan vroeg rijpende iepenzaden benutten.'),L('Chloris chloris','Zaden',[4,5,6],'Kan kleine boomzaden zoeken wanneer de iep vrucht draagt.')])
add('Prunus padus','Gewone vogelkers','Bird cherry','Boom of struik','De witte bloemtrossen vallen op in het voorjaar. Later rijpen kleine donkere steenvruchten die door onder meer lijsters worden gegeten.',
 'Witte bloemen staan in langgerekte, vaak hangende trossen.|Ovale bladeren hebben een fijn gezaagde rand.|De kleine vruchten worden glanzend zwart en blijven aan een trossteel hangen.',
 'Amerikaanse vogelkers bloeit later en heeft doorgaans glanzender blad; bekijk bladonderkant, bloemtros en standplaats samen.',
 [S('Voorjaar',[4,5,6],'De witte bloemtrossen trekken insecten aan.'),S('Zomer en najaar',[7,8,9],'Rijpe zwarte vruchten kunnen lijsters aantrekken.')],
 'Europa en grote delen van gematigd Azië. In België en Nederland inheems, vooral in vochtiger bossen en struwelen.',WT+'bird-cherry/',
 [L('Turdus merula','Vruchten',[7,8,9],'Eet rijpe vogelkersvruchten.',True),L('Turdus philomelos','Vruchten',[7,8,9],'Kan de rijpe steenvruchten eten.',True)])
add('Viburnum opulus','Gelderse roos','Guelder rose','Struik','De platte witte bloemschermen en rode vruchttrossen maken Gelderse roos herkenbaar. Het dichte struikwerk biedt ook dekking.',
 'Drielobbige, getande bladeren staan tegenover elkaar.|Platte bloemschermen hebben grote buitenste bloemen rond een kleiner bloemencentrum.|De ronde vruchten zijn glanzend, doorschijnend rood.',
 'Sneeuwbal-cultivars kunnen afwijkende bolvormige bloeiwijzen en weinig of geen vruchten hebben.',
 [S('Voorjaar en zomer',[5,6,7],'De bloei trekt onder meer zweefvliegen aan.'),S('Najaar en winter',WINTER,'Rode vruchten kunnen lang blijven hangen en later door vogels worden gegeten.')],
 'Europa en delen van Azië en Noord-Afrika. In België en Nederland inheems in vochtige bossen, hagen en struwelen.',WT+'guelder-rose/',
 [L('Pyrrhula pyrrhula','Vruchten',WINTER,'Kan de rode vruchten benutten.',True),L('Turdus viscivorus','Vruchten',WINTER,'Eet vruchten van Gelderse roos wanneer die beschikbaar zijn.',True)])
add('Cornus sanguinea','Rode kornoelje','Common dogwood','Struik','Rode kornoelje vormt vaak dicht struweel. De bessen leveren voedsel en de vertakte groei biedt beschutting aan kleine vogels.',
 'Tegenoverstaande ovale bladeren hebben opvallend naar de punt gebogen zijnerven.|Jonge takken kleuren aan de zonzijde vaak rood.|Na roomwitte bloei ontstaan kleine zwarte vruchten.',
 'Gele kornoelje bloeit geel vóór het blad en krijgt rode vruchten. Tuincultivars kunnen afwijkende takkleuren hebben.',
 [S('Voorjaar en zomer',[5,6,7],'Bloemschermen trekken insecten; het blad en dichte takwerk vormen dekking.'),S('Najaar',[8,9,10,11],'Zwarte vruchten rijpen tussen rood verkleurend blad.')],
 'Grote delen van Europa en West-Azië. In de Lage Landen inheems op veelal wat rijkere bodem en ook veel in hagen aangeplant.',WT+'dogwood/',
 [L('Turdus merula','Vruchten',[8,9,10,11],'Kan rijpe bessen in dit struweel benutten.'),L('Sylvia atricapilla','Struweel',[5,6,7,8,9],'Kan het dichte struikwerk gebruiken om te schuilen en te foerageren.')])
add('Euonymus europaeus','Wilde kardinaalsmuts','European spindle','Struik','De roze vruchtkleppen met oranje zaden zijn het opvallendste kenmerk. Het struikwerk draagt ook insecten en biedt dekking.',
 'Ovale, fijn getande bladeren staan meestal tegenover elkaar.|Jonge groene twijgen kunnen enigszins vierkant aanvoelen.|Roze vierlobbige capsules openen rond oranje omhulde zaden.',
 'De vruchten zijn geen gewone bessen. Tuinsoorten van kardinaalsmuts kunnen sterk afwijkende bladeren hebben.',
 [S('Voorjaar en zomer',[5,6,7],'Bladluizen en rupsen gebruiken het blad; insecteneters kunnen hiervan profiteren.'),S('Najaar',[9,10,11],'De roze-oranje vruchtjes vallen op tussen verkleurend blad.')],
 'Grote delen van Europa tot West-Azië. In België en Nederland inheems, vooral op rijkere, vaak kalkhoudende bodem.',WT+'spindle/',
 [L('Passer domesticus','Insecten',[5,6,7],'Kan bladluizen en andere kleine dieren op de struik benutten.',True)])
add('Frangula alnus','Sporkehout','Alder buckthorn','Struik','Sporkehout draagt vaak bloemen en verschillende rijpingsstadia van vruchten tegelijk. Rijpe vruchten kunnen vooral lijsters aantrekken.',
 'Gladde ovale bladeren hebben opvallende, naar de punt gebogen zijnerven.|De bladeren staan verspreid en de twijgen dragen geen doorns.|Kleine vruchten veranderen van groen via rood naar zwart.',
 'Wegedoorn heeft vaak tegenoverstaande of bijna tegenoverstaande bladeren, een fijner getande rand en soms een doorn aan de twijgtop.',
 [S('Voorjaar en zomer',[5,6,7,8],'De lange bloei biedt insecten voedsel; jonge vruchten groeien tussen het blad.'),S('Zomer en najaar',[7,8,9,10],'Zwarte rijpe vruchten worden door vogels gegeten; niet alle vruchten rijpen tegelijk.')],
 'Europa en delen van West-Azië en Noord-Afrika. In de Lage Landen inheems, vaak op vochtige, wat voedselarmere bodem.',WT+'alder-buckthorn/',
 [L('Turdus merula','Vruchten',[7,8,9,10],'Kan rijpe sporkehoutvruchten benutten.'),L('Turdus philomelos','Vruchten',[7,8,9,10],'Kan rijpe vruchten eten in bosranden en struwelen.')])
add('Ligustrum vulgare','Wilde liguster','Wild privet','Struik','Wilde liguster vormt dichte beschutting en kan in zachte winters een deel van het blad houden. Ongesnoeide twijgen kunnen bloeien en zwarte bessen dragen.',
 'Kleine smalle ovale bladeren staan tegenover elkaar en hebben een gave rand.|Witte bloemetjes staan in trossen aan de uiteinden van twijgen.|De rijpe bessen zijn zwart en staan in vertakte groepjes.',
 'Veel tuinheggen zijn andere ligustersoorten of cultivars. Sterk geschoren heggen bloeien en dragen vruchten minder gemakkelijk.',
 [S('Zomer',[6,7,8],'Bloeiende twijgen trekken insecten; het dichte blad biedt dekking.'),S('Najaar en winter',WINTER,'Bessen kunnen blijven hangen en de struik behoudt soms nog blad.')],
 'West-, Midden- en Zuid-Europa en aangrenzende gebieden. Inheems in delen van België en Nederland, daarnaast veel aangeplant.',WLT+'trees-and-shrubs/wild-privet',
 [L('Sylvia atricapilla','Beschutting',[4,5,6,7,8,9],'Kan dichte ligusterstruiken benutten als dekking en foerageerplek.'),L('Turdus merula','Struweel',ALL,'Kan schuilen in de struik en beschikbare rijpe bessen benutten.')])
add('Juniperus communis','Jeneverbes','Common juniper','Heester','Jeneverbes is een groenblijvende heester met scherpe naalden. De besachtige kegels rijpen langzaam en worden door verschillende lijsters gegeten.',
 'Scherpe naalden staan in kransen van drie.|Op elke naald is een brede lichte streep zichtbaar.|Groene onrijpe kegels kleuren later blauwzwart en krijgen een waslaag.',
 'Andere tuinconiferen kunnen geschubde bladeren of andere kegels hebben. Taxus heeft vlakke zachte naalden en rode zaadomhulsels.',
 [S('Voorjaar en zomer',[4,5,6,7,8],'De dichte naalden bieden schuilplaatsen en nestdekking.'),S('Najaar en winter',WINTER,'Rijpe blauwzwarte kegels kunnen lijsters aantrekken.')],
 'Grote delen van het noordelijk halfrond. In België en Nederland plaatselijk inheems, vooral op heide, duinen en droge schrale gronden.',WT+'juniper/',
 [L('Turdus pilaris','Vruchten',WINTER,'Eet rijpe besachtige kegels van jeneverbes.',True),L('Turdus philomelos','Vruchten',WINTER,'Kan de rijpe kegels benutten.',True),L('Turdus viscivorus','Vruchten',WINTER,'Eet beschikbare rijpe kegels.',True),L('Turdus torquatus','Vruchten',[8,9,10],'Kan tijdens trek of in het broedgebied jeneverbesvruchten eten.',True),L('Regulus regulus','Beschutting',ALL,'Kan de dichte groenblijvende heester benutten.',True),L('Regulus ignicapilla','Beschutting',ALL,'Kan in dichte jeneverbesvegetatie schuilen of foerageren.',True),L('Lyrurus tetrix','Dekking',ALL,'Kan jeneverbesstruweel als onderdeel van geschikt heide- en bosrandhabitat gebruiken.',True)])
add('Ribes rubrum','Aalbes','Red currant','Struik','Aalbes draagt in de zomer doorschijnende rode vruchten. De struik biedt naast vruchten ook een laag en dicht takkenstelsel.',
 'Bladeren zijn handnervig en meestal drie- tot vijflobbig.|De rode vruchten hangen in slanke trossen.|De twijgen hebben geen stekels of doorns.',
 'Veel tuinrassen behoren tot een complex van nauw verwante soorten en kruisingen. Kruisbes heeft meestal stekels en anders geplaatste vruchten.',
 [S('Voorjaar',[4,5],'Kleine bloemen verschijnen in trossen tussen het uitlopende blad.'),S('Zomer',[6,7,8],'Rijpe vruchten kunnen door vogels worden meegenomen; beschutting blijft aanwezig.')],
 'Europa; in de Lage Landen in vochtige bossen en struwelen, maar ook zeer vaak gekweekt en verwilderd. Wilde vormen en tuinrassen zijn niet altijd eenvoudig te scheiden.',FLORA+'aalbes/',
 [L('Turdus merula','Vruchten',[6,7,8],'Kan rijpe aalbessen eten wanneer ze beschikbaar zijn.'),L('Sylvia borin','Struweel',[5,6,7,8],'Kan dicht, bladerrijk struikwerk als foerageerplek en dekking benutten.')])
add('Vaccinium myrtillus','Blauwe bosbes','Bilberry','Dwergstruik','Blauwe bosbes vormt lage vegetaties op zure bodem. Niet alleen de vruchten, maar ook de dekking en ongewervelden in zo’n vegetatie kunnen voor vogels belangrijk zijn.',
 'De jonge takken zijn groen en duidelijk kantig.|Kleine ovale bladeren hebben een fijn getande rand.|Donkerblauwe vruchten staan meestal afzonderlijk en hebben een klein kroontje.',
 'Rode bosbes heeft leerachtige groenblijvende bladeren en rode vruchten. Gekweekte blauwe bessen zijn doorgaans andere soorten.',
 [S('Voorjaar en zomer',[4,5,6,7],'Jong blad en bloei verschijnen; een rijke ondergroei kan veel ongewervelden dragen.'),S('Zomer en najaar',[7,8,9],'Rijpe bessen zijn beschikbaar; de lage vegetatie blijft dekking geven.')],
 'Gematigde en noordelijke delen van Europa en Azië. In België en Nederland op zure, vaak voedselarme bos- en heidebodems.',FLORA+'blauwe_bosbes/',
 [L('Tetrao urogallus','Ondergroei',[4,5,6,7,8,9],'Bosbesrijke ondergroei kan voedsel en dekking bieden; kuikens zoeken er ook ongewervelden.'),L('Lyrurus tetrix','Dekking en voedsel',[5,6,7,8,9],'Kan bosbesvegetatie benutten als onderdeel van geschikt bosrand- en heidehabitat.')],
 extra=['https://www.rspb.org.uk/birds-and-wildlife/capercaillie'])
add('Calluna vulgaris','Struikhei','Heather','Dwergstruik','Struikhei bouwt lage, houtige vegetaties op zure bodem. Jonge scheuten en heidestructuur spelen een rol voor heidevogels; oude en jonge heide vervullen verschillende functies.',
 'Kleine schubachtige blaadjes staan tegenover elkaar aan houtige twijgen.|De kleine roze-paarse bloemen staan langs de twijguiteinden.|Volwassen planten vertakken sterk en vormen een lage struik.',
 'Dophei heeft duidelijker naaldachtige blaadjes in kransen en grotere klokvormige bloemen.',
 [S('Zomer en najaar',[7,8,9,10],'Bloeiende hei trekt insecten; struikjes kunnen als uitzichtpunt dienen.'),S('Winter en voorjaar',[11,12,1,2,3,4],'Houtige heidestructuur blijft aanwezig; jonge scheuten kunnen voedsel zijn.')],
 'Grote delen van Europa en aangrenzende gebieden. In België en Nederland inheems op zure heide-, bos- en veenbodems.',WLT+'wildflowers/heather',
 [L('Lagopus scotica','Heidescheuten',ALL,'Eet onder meer heide; struikhei is een belangrijke voedselplant in geschikt heidegebied.',True),L('Saxicola rubicola','Uitzichtpunten',[3,4,5,6,7,8,9],'Kan heidestruikjes als uitkijkpost gebruiken in open, structuurrijk terrein.')],
 extra=['https://www.rspb.org.uk/birds-and-wildlife/red-grouse'])
add('Cirsium vulgare','Speerdistel','Spear thistle','Kruid','Speerdistel biedt zomerse bloemen voor insecten en later zaden voor zaadeters. Uitgebloeide hoofdjes zijn daarom nog waardevol.',
 'Diep ingesneden bladeren dragen stevige scherpe stekels.|De plant heeft gevleugelde, stekelige stengels.|Paarse bloemhoofdjes staan boven een sterk stekelig omwindsel.',
 'Akkerdistel heeft meestal kleinere hoofdjes en vormt vaak worteluitlopers; kale jonker groeit vaker op natte bodem.',
 [S('Zomer',[6,7,8,9],'De paarse bloemen worden door insecten bezocht.'),S('Najaar en winter',[8,9,10,11,12,1,2],'Laat rijpe hoofdjes staan zodat vogels bij de zaden kunnen.')],
 'Europa, West-Azië en Noord-Afrika; elders ingeburgerd. In België en Nederland algemeen op open, verstoorde en grazige plekken.',WLT+'wildflowers/spear-thistle',
 [L('Carduelis carduelis','Zaden',[8,9,10,11,12,1,2],'Haalt zaden uit rijpe distelhoofdjes.',True)],extra=['https://www.rspb.org.uk/birds-and-wildlife/goldfinch'])
add('Arctium lappa','Grote klit','Greater burdock','Kruid','Grote klit vormt forse bladeren en bloemhoofdjes die later als klitten blijven staan. In ruige randen levert de plant structuur, insecten en zaden.',
 'Grote hartvormige bladeren hebben een bleke, viltige onderkant.|De paarse hoofdjes hebben omwindselblaadjes met gekromde haakjes.|De hoge plant vertakt; de klitten blijven makkelijk aan vacht of kleding hangen.',
 'Gewone klit heeft doorgaans kleinere, anders gegroepeerde hoofdjes. Voor zeker onderscheid kunnen meer kenmerken nodig zijn.',
 [S('Zomer',[7,8,9],'De paarse bloemen trekken insecten in ruige bermen en randen.'),S('Najaar en winter',[9,10,11,12,1,2],'Droge hoofdjes behouden zaden en de stengels geven structuur.')],
 'Europa en gematigd Azië, elders ingevoerd. In België en Nederland in ruigten en bermen op doorgaans voedselrijke bodem.',WLT+'wildflowers/greater-burdock',
 [L('Carduelis carduelis','Zaden',[8,9,10,11,12,1,2],'Kan rijpe zaden in ruige vegetaties met klitten zoeken.')])
add('Centaurea jacea','Knoopkruid','Brown knapweed','Kruid','Knoopkruid maakt bloemrijke graslanden aantrekkelijk voor insecten. De uitgebloeide hoofdjes kunnen daarnaast kleine zaden leveren.',
 'Roze-paarse hoofdjes hebben bruine, papierachtige omwindselblaadjes.|De langwerpige bladeren hebben geen distelstekels.|De stengels vertakken en dragen meerdere bloemhoofdjes.',
 'Andere centauries en kruisingen lijken sterk op knoopkruid. Kijk nauwkeurig naar het omwindsel rond het bloemhoofdje.',
 [S('Zomer',[6,7,8,9],'Bloeiende hoofdjes worden druk door insecten bezocht.'),S('Najaar en winter',[9,10,11,12,1,2],'Laat een deel van de rijpe hoofdjes staan voor zaden en structuur.')],
 'Europa en aangrenzende gebieden. In België en Nederland in graslanden en bermen; verwante vormen en kruisingen maken de afbakening soms lastig.',FLORA+'knoopkruid/',
 [L('Carduelis carduelis','Zaden',[8,9,10,11,12,1,2],'Kan rijpe hoofdjes op kleine zaden afzoeken in bloemrijke graslanden.')])
add('Plantago lanceolata','Smalle weegbree','Ribwort plantain','Kruid','De smalle geribde bladeren staan in een rozet. De korte hoofdjes blijven na de bloei vaak lang staan en leveren kleine zaden.',
 'Smalle lancetvormige bladeren hebben enkele sterke lengteribben.|Bladeren staan vooral in een rozet onderaan de plant.|Bladloze stelen dragen korte hoofdjes met uitstekende witte meeldraden.',
 'Grote weegbree heeft bredere bladeren en lange, anders gevormde aren.',
 [S('Voorjaar en zomer',[4,5,6,7,8],'De korte bloeiaartjes tonen een lichte krans van meeldraden.'),S('Najaar en winter',[9,10,11,12,1,2],'Rijpe hoofdjes kunnen lang beschikbaar blijven voor zaadeters.')],
 'Van oorsprong Europa, West-Azië en Noord-Afrika; inmiddels veel wijder verspreid. Algemeen in Belgische en Nederlandse graslanden en bermen.',WLT+'wildflowers/ribwort-plantain',
 [L('Carduelis carduelis','Zaden',[8,9,10,11,12,1,2],'Kan de zaden uit rijpe hoofdjes halen.',True)])
add('Stellaria media','Vogelmuur','Common chickweed','Kruid','Vogelmuur groeit laag en kan gedurende een groot deel van het jaar bloeien en zaad vormen. In open stukjes tuin en landbouwgrond is het een kleine voedselbron.',
 'Kleine ovale blaadjes staan tegenover elkaar aan dunne stengels.|De vijf witte kroonblaadjes zijn zo diep ingesneden dat het er tien lijken.|De stengel heeft meestal één lengterij fijne haren.',
 'Andere muur- en hoornbloemsoorten kunnen erop lijken; let ook op beharing en bloembouw.',
 [S('Voorjaar en zomer',[3,4,5,6,7,8],'Bloemen en kleine zaadkapsels kunnen tegelijk aanwezig zijn.'),S('Najaar en zachte winter',[9,10,11,12,1,2],'Bij zacht weer kan de plant blijven groeien en opnieuw zaad vormen.')],
 'Oorspronkelijk gematigde delen van Eurazië; inmiddels vrijwel wereldwijd. Zeer algemeen op voedselrijke open bodem in België en Nederland.',WLT+'wildflowers/common-chickweed',
 [L('Passer domesticus','Voedsel',ALL,'Kan kleine zaden en ander beschikbaar voedsel zoeken op open plekken met vogelmuur.'),L('Passer montanus','Foerageerplek',ALL,'Kan in kruidenrijke, open grond met vogelmuur foerageren.')],
 extra=['https://www.gardenorganic.org.uk/expert-advice/garden-management/weeds/weed-datasheets/common-chickweed'])
add('Senecio vulgaris','Klein kruiskruid','Groundsel','Kruid','Klein kruiskruid is een kleine pionier op open grond. Het kan in korte tijd van bloei naar rijpe zaadhoofdjes gaan.',
 'Kleine cilindrische hoofdjes bevatten gele buisbloemen, meestal zonder opvallende gele lintbloemen.|De buitenste korte omwindselblaadjes hebben vaak zwarte puntjes.|Onregelmatig gelobde bladeren staan langs een zachte groene stengel.',
 'Andere kruiskruiden hebben vaak duidelijkere straalbloemen of andere bladeren; bekijk meer dan alleen de bloemkleur.',
 [S('Voorjaar en zomer',[3,4,5,6,7,8],'Bloemen en rijpe hoofdjes volgen elkaar snel op.'),S('Najaar en zachte winter',[9,10,11,12,1,2],'Nieuwe generaties kunnen bij zacht weer blijven bloeien en zaad zetten.')],
 'Van oorsprong Eurazië en Noord-Afrika; inmiddels breed verspreid. Algemeen op open, verstoorde bodem in de Lage Landen.',WLT+'wildflowers/groundsel',
 [L('Carduelis carduelis','Zaden',ALL,'Kan rijpe zaadhoofdjes op kleine zaden afzoeken.'),L('Chloris chloris','Foerageerplek',ALL,'Kan voedsel zoeken in open kruidenvegetatie met rijpe zaden.')],
 extra=['https://www.gardenorganic.org.uk/expert-advice/garden-management/weeds/weed-datasheets/groundsel'])
add('Rumex acetosa','Veldzuring','Common sorrel','Kruid','Veldzuring is een herkenbare plant van veel graslanden. Na de bloei blijven vaak roodbruine zaadpluimen staan tussen andere kruiden en grassen.',
 'Langwerpige bladeren hebben een pijlvormige voet met naar beneden gerichte slippen.|De kleine bloemen staan in een losse, vaak rood aangelopen pluim.|Bladeren hoger aan de stengel zijn kleiner en omvatten die deels.',
 'Schapenzuring is doorgaans kleiner en heeft anders gerichte bladslippen. Andere zuringsoorten hebben bredere of golvende bladeren.',
 [S('Voorjaar en zomer',[4,5,6,7],'De bloempluimen steken boven de grasvegetatie uit.'),S('Zomer en najaar',[7,8,9,10],'Rijpende zaadpluimen dragen bij aan een gevarieerde kruidenrijke vegetatie.')],
 'Europa en delen van Azië, elders ingevoerd. In België en Nederland algemeen in graslanden en bermen met uiteenlopende vochtigheid.',WLT+'wildflowers/common-sorrel',
 [L('Linaria cannabina','Foerageergebied',[6,7,8,9,10],'Kan kleine zaden zoeken in open, kruidenrijke grasvegetatie waarin ook veldzuring groeit.')])
add('Poa pratensis','Veldbeemdgras','Smooth meadow-grass','Gras','Veldbeemdgras is een overblijvend gras met ondergrondse uitlopers. Voor vogels is vooral de combinatie van open grasstructuur, ongewervelden en rijpe zaden van belang.',
 'De bladtop is bootvormig samengevouwen.|De bloeiwijze is een open, min of meer piramidale pluim met kleine aartjes.|De plant kan via ondergrondse uitlopers dichte matten vormen.',
 'Ruw beemdgras en andere beemdgrassen lijken sterk op deze soort. Tongvorm, beharing en ruwheid zijn voor een zeker onderscheid belangrijk.',
 [S('Voorjaar en zomer',[4,5,6,7],'De pluimen komen tevoorschijn; ongewervelden leven in en tussen de vegetatie.'),S('Zomer en najaar',[7,8,9,10],'Uitgerijpte zaden en een afwisselende grasstructuur kunnen vogels helpen.')],
 'Oorspronkelijk grote delen van het noordelijk halfrond en veel aangeplant. Algemeen in graslanden, bermen en gazons in België en Nederland.',WLT+'grasses-sedges-and-rushes/smooth-meadow-grass',
 [L('Anthus pratensis','Grasland',[3,4,5,6,7,8,9],'Kan ongewervelden zoeken in open grasland met deze soort; de vegetatiestructuur bepaalt mede de geschiktheid.'),L('Alauda arvensis','Open vegetatie',[3,4,5,6,7,8,9],'Kan foerageren in geschikt open grasland; dit is geen exclusieve relatie met veldbeemdgras.')])

def build(root=ROOT):
    previous=json.loads((root/'Docs/Data/NaturePlantsCuratedV7.json').read_text())
    world=json.loads((root/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())
    birds={b['scientificName']:b for b in world}
    result=list(previous);audit=[]
    if len(ROWS)!=25:raise ValueError('Expected exactly 25 new plants')
    for i,entry in enumerate(ROWS):
        plant_id='nature:'+entry['latin'].lower().replace(' ','-')
        atlas='nature-v8-atlas-'+str(i//2+1).zfill(2)
        y=(i%2)/2
        regions={role:dict(x=column/3,y=y,width=1/3,height=1/2) for column,role in enumerate(['leaf','dynamic','study'])}
        sources=[dict(title=('Woodland Trust' if 'woodlandtrust' in entry['source'] else 'Flora van Nederland' if 'floravannederland' in entry['source'] else 'The Wildlife Trusts')+' · '+entry['english'],url=entry['source'])]
        for url in entry['extra']:sources.append(dict(title='Aanvullende soortinformatie',url=url))
        relations=[];evidence=[]
        for link in entry['links']:
            if link['latin'] not in birds:raise ValueError('Unknown bird scientific name: '+link['latin'])
            b=birds[link['latin']]
            relations.append(dict(speciesID=b['id'],kind=link['kind'],months=link['months'],detail=link['detail']))
            evidence.append(dict(speciesID=b['id'],scientificName=link['latin'],kind=link['kind'],evidenceLevel=link['evidence']))
        result.append(dict(id=plant_id,dutchName=entry['dutch'],englishName=entry['english'],scientificName=entry['latin'],aliases=[],category=entry['category'],summary=entry['summary'],recognition=entry['tips'],confusion=entry['confusion'],seasons=entry['seasons'],relations=relations,sources=sources,distributionSummary=entry['distribution'],artworkAtlas=atlas,artworkRegions=regions))
        audit.append(dict(id=plant_id,scientificName=entry['latin'],sources=sources,relations=evidence,reviewMethod='manual reading of plant profiles, botanical descriptions and selected bird profiles; contextual associations are conditional, not exclusive feeding claims',independentBotanicalReview=False))
    if len({p['id'] for p in result})!=len(result):raise ValueError('Duplicate plant IDs')
    report=dict(addedPlants=25,totalPlants=len(result),addedBirdLinks=sum(len(p['relations']) for p in result[len(previous):]),totalBirdLinks=sum(len(p['relations']) for p in result),plants=audit,notes=['Original 30 entries are retained exactly.','Species-explicit refers to the source naming the bird or its unambiguous common name. Ecological-context links are manually curated conditional habitat/foraging associations, not observed records or claims of exclusive host use.','No links inferred automatically from the broad EltonTraits food classes.','Texts are original Dutch summaries; no external photos or illustrations are copied.'])
    return result,report

def main():
    result,report=build()
    (ROOT/'BirdingCompanion/Resources/NatureElements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'Docs/NaturePlantExpansionV8_20261229.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ['plants','notes']})

if __name__=='__main__':main()
