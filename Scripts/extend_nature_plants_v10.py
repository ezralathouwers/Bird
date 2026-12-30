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

add('Acer platanoides','Noorse esdoorn','Norway maple','Boom','Noorse esdoorn draagt in het voorjaar opvallend geelgroene bloemen. In een gemengd park of bos kunnen vogels in de kroon naar ongewervelden zoeken en de beschutting benutten.',
 'Handvormige bladeren hebben meestal vijf lange, spitse lobben.|Geelgroene bloemtuilen verschijnen kort voor of tegelijk met het jonge blad.|De vleugels van de dubbele vruchten staan zeer wijd uiteen.',
 'Gewone esdoorn heeft minder lang toegespitste bladlobben en afhangende bloemtrossen. Bekijk blad en vruchten samen.',
 [S('Voorjaar en zomer',[4,5,6,7],'Bloei en jong blad brengen leven in de kroon; bladbewonende insecten kunnen vogels aantrekken.'),S('Najaar',[9,10,11],'De gevleugelde zaden rijpen en het blad verkleurt geel.')],
 'Van nature in delen van Europa en westelijk Azië; in België en Nederland veel aangeplant en plaatselijk verwilderd.',FLORA+'noorse_esdoorn/',
 [L('Cyanistes caeruleus','Insecten',GROW,'Kan in een gemengde boomkroon kleine ongewervelden van bladeren en twijgen halen.'),L('Parus major','Beschutting',ALL,'Kan de kroon gebruiken als dekking en om te foerageren in een gevarieerd park of bos.')])
add('Populus alba','Witte abeel','White poplar','Boom','Witte abeel is van ver herkenbaar aan het zilverwitte oplichten van het blad. Oudere bomen kunnen in een geschikte omgeving rustplaatsen en later ook holtes bieden.',
 'Bladeren zijn bovenaan groen en onderaan opvallend witviltig.|Vooral bladeren op lange scheuten zijn onregelmatig handvormig gelobd.|De lichte schors heeft donkere ruitachtige vlekken en wordt onderaan ruwer.',
 'Grauwe abeel is een kruising met ratelpopulier en heeft vaak minder diep gelobde bladeren met een grijzere onderkant.',
 [S('Voorjaar en zomer',[3,4,5,6,7],'Katjes verschijnen vroeg; later kunnen insecteneters tussen het blad zoeken.'),S('Herfst en winter',[10,11,12,1,2],'De takstructuur biedt zitplaatsen; geschikte holtes in oudere bomen blijven het hele jaar bruikbaar.')],
 'Van Europa tot westelijk en centraal Azië. In de Lage Landen veel aangeplant en verwilderd, onder meer in duin- en rivierlandschappen.',FLORA+'witte_abeel/',
 [L('Dendrocopos major','Oudere bomen',ALL,'Kan in geschikte oude of deels afgestorven bomen naar voedsel zoeken en een nestholte uithakken.'),L('Cyanistes caeruleus','Insecten',GROW,'Kan in de kroon rupsen en andere kleine ongewervelden zoeken.')])
add('Salix viminalis','Katwilg','Common osier','Struik','Katwilg vormt lange, buigzame scheuten met bijzonder smalle bladeren. Dichte wilgenbegroeiing langs water kan insecteneters voedsel en dekking bieden.',
 'De bladeren zijn zeer lang en smal, met een enigszins omgerolde rand.|De bladonderkant is grijsgroen tot zilverachtig behaard.|Veel lange, grotendeels rechtopstaande scheuten vertrekken laag uit de struik.',
 'Andere smalbladige wilgen en kruisingen kunnen sterk lijken. Bladbeharing, knoppen en katjes samen geven meer houvast.',
 [S('Voorjaar',[3,4,5],'Katjes verschijnen vroeg, voor het meeste blad zich heeft ontvouwd.'),S('Zomer',[6,7,8],'Het blad en de jonge twijgen kunnen veel kleine ongewervelden dragen.')],
 'Europa en delen van Azië; in België en Nederland langs water en op vochtige grond, ook aangeplant voor wilgenteelt.',FLORA+'katwilg/',
 [L('Phylloscopus trochilus','Struweel',[4,5,6,7,8],'Kan lage wilgenvegetatie gebruiken om ongewervelden te zoeken.'),L('Cyanistes caeruleus','Insecten',GROW,'Kan blad en dunne twijgen afzoeken naar rupsen en andere kleine dieren.')])
add('Salix purpurea','Bittere wilg','Purple willow','Struik','Bittere wilg heeft fijne, vaak roodachtige twijgen en smalle blauwgroene bladeren. Als onderdeel van oeverstruweel biedt de struik vooral structuur en insectenrijk blad.',
 'Smalle bladeren zijn vaak het breedst boven het midden en hebben een dof blauwgroene onderkant.|Een deel van de bladeren en knoppen staat bijna tegenover elkaar.|Jonge, buigzame twijgen zijn vaak roodbruin tot paarsachtig.',
 'Katwilg heeft veel langere bladeren met sterkere zilverige beharing. Kruisingen maken wilgen soms moeilijk op naam te brengen.',
 [S('Voorjaar',[3,4,5],'Kleine katjes ontwikkelen zich vroeg in het jaar.'),S('Zomer',[6,7,8],'Een dichte struik kan insecteneters dekking en foerageerruimte geven.')],
 'Een wilg van Europa, noordelijk Afrika en westelijk Azië. In België en Nederland vooral langs rivieren en op vochtige, open plaatsen, deels aangeplant.',WIKI+'Salix_purpurea',
 [L('Phylloscopus trochilus','Struweel',[4,5,6,7,8],'Kan tussen lage wilgentakken naar ongewervelden zoeken.'),L('Curruca communis','Beschutting',[4,5,6,7,8],'Kan een open landschap met lage, dichte struiken als dekking en foerageergebied benutten.')])
add('Tilia tomentosa','Zilverlinde','Silver lime','Boom','Zilverlinde toont bij wind een opvallend zilveren bladonderkant. De boom wordt veel in parken en straten aangeplant en kan in een groene omgeving dekking aan vogels geven.',
 'De hartvormige bladeren hebben een gezaagde rand.|De onderkant is dicht wit tot grijs viltig behaard.|Kleine bloeiwijzen en later nootjes hangen aan een lang, bleek schutblad.',
 'Winter- en zomerlinde hebben geen gelijkmatig dicht witviltige bladonderkant. Kijk ook naar beharing en knoppen.',
 [S('Voorjaar en zomer',[5,6,7],'De dichte kroon ontwikkelt zich; bloemen verschijnen later dan bij veel andere lindes.'),S('Najaar',[9,10,11],'Bladeren vergelen en nootjes rijpen aan hun schutbladen.')],
 'Van nature vooral Zuidoost-Europa en aangrenzend westelijk Azië. In de Lage Landen voornamelijk een aangeplante park- en straatboom.',WIKI+'Tilia_tomentosa',
 [L('Parus major','Beschutting',ALL,'Kan de kroon in een gevarieerde groene omgeving als dekking of foerageerplek gebruiken.'),L('Columba palumbus','Nestplaats',[3,4,5,6,7,8,9],'Kan een voldoende dichte, geschikte kroon gebruiken om een nest te bouwen.')])
add('Abies alba','Gewone zilverspar','European silver fir','Boom','Gewone zilverspar is een grote groenblijvende naaldboom met rechtopstaande kegels. Naaldrijk bos biedt gespecialiseerde kleine insecteneters veel fijne twijgen om af te zoeken.',
 'Platte naalden hebben onderaan twee lichte huidmondjesbanden.|De naaldtop is vaak afgerond of licht ingedeukt en de naalden staan grotendeels zijdelings.|Kegels staan rechtop op hogere takken en vallen bij rijpheid uiteen.',
 'Fijnspar draagt hangende kegels en scherpere naalden. Douglasspar heeft hangende kegels met opvallende drietandige uitsteeksels.',
 [S('Voorjaar en zomer',[4,5,6,7],'Nieuwe scheuten groeien uit en kleine insecteneters zoeken tussen de naalden.'),S('Najaar en winter',[9,10,11,12,1,2],'De groenblijvende takken blijven dekking en foerageerruimte bieden.')],
 'Van nature vooral in bergbossen van midden- en Zuid-Europa. In België en Nederland doorgaans aangeplant in bossen, parken en tuinen.',WIKI+'Abies_alba',
 [L('Regulus regulus','Insecten',ALL,'Kan kleine ongewervelden van naalden en fijne takjes halen in geschikt naaldbos.'),L('Periparus ater','Naaldbos',ALL,'Kan naaldrijke bomen gebruiken om voedsel te zoeken en dekking te vinden.')])
add('Larix decidua','Europese lariks','European larch','Boom','Europese lariks is een naaldboom die in de herfst zijn naalden verliest. De kleine kegels bevatten zaden die voor naaldbosvogels interessant kunnen zijn.',
 'Zachte naalden staan in bundeltjes op korte zijtakjes.|De naalden kleuren in de herfst goudgeel en vallen daarna af.|Kleine, vrij ronde kegels blijven vaak langer aan de twijgen zitten.',
 'Japanse lariks heeft vaak sterker naar buiten omgebogen kegelschubben. Hybriden komen veel voor in aanplant.',
 [S('Voorjaar en zomer',[4,5,6,7],'Frisgroene naaldbundels en jonge kegels verschijnen aan de takken.'),S('Najaar en winter',[9,10,11,12,1,2],'De boom wordt goudgeel en daarna kaal; kleine kegels blijven zichtbaar.')],
 'Van nature in gebergten van midden-Europa, waaronder de Alpen. In de Lage Landen veel aangeplant in bossen en parken.',WT+'european-larch/',
 [L('Spinus spinus','Zaden',WINTER,'Kan kleine zaden uit geschikte larikskegels halen.'),L('Loxia curvirostra','Kegelzaden',ALL,'Kan bij een geschikt zaadaanbod larikskegels openen; voedselkeuze verschilt met plaats en jaar.')])
add('Pseudotsuga menziesii','Douglasspar','Douglas fir','Boom','Douglasspar is in Europese bossen een aangeplante Noord-Amerikaanse naaldboom. De hangende kegels met drietandige dekschubben zijn een goed herkenningspunt.',
 'Zachte, platte naalden blijven groen in de winter.|Onder de kegelschubben steken opvallende drietandige dekschubben uit.|Oudere bomen krijgen een dikke, diep gegroefde schors.',
 'Bij fijnspar ontbreken de uitstekende drietandige dekschubben. Zilversparren dragen rechtopstaande kegels.',
 [S('Voorjaar en zomer',[4,5,6,7],'Nieuwe scheuten en ongewervelden in het naalddek bieden foerageermogelijkheden.'),S('Najaar en winter',[9,10,11,12,1,2],'Rijpende kegels kunnen zaden leveren; de kroon blijft groen.')],
 'Van nature in westelijk Noord-Amerika. In België en Nederland veel aangeplant als bosboom en soms in parken.',FLORA+'douglasspar/',
 [L('Regulus regulus','Insecten',ALL,'Kan in een geschikte naaldbosomgeving fijne twijgen en naalden afzoeken.'),L('Periparus ater','Zaden en insecten',ALL,'Kan in naaldboomkronen ongewervelden en beschikbare zaden zoeken.')])
add('Pinus nigra','Zwarte den','Black pine','Boom','Zwarte den heeft een donkere stam en lange, stevige naalden. De kegels kunnen zaadetende vogels aantrekken, vooral waar geschikte bomen in een gevarieerd bos staan.',
 'Stevige, donkergroene naalden staan in paren en zijn vaak duidelijk langer dan bij grove den.|De stam blijft tot hoog in de boom grijsbruin tot donker van kleur.|Eivormige kegels dragen verdikte, enigszins puntige schubben.',
 'Grove den heeft meestal kortere naalden en een duidelijk oranjerode bovenstam. Verschillende ondersoorten van zwarte den verschillen onderling.',
 [S('Voorjaar en zomer',[4,5,6,7],'Nieuwe scheuten en jonge kegels ontwikkelen zich.'),S('Najaar en winter',[9,10,11,12,1,2],'Beschikbare kegelzaden en de groenblijvende kroon blijven van belang voor naaldbosvogels.')],
 'Van nature verspreid in Zuid-Europa en aangrenzend westelijk Azië. In de Lage Landen aangeplant, onder meer in bossen en duingebieden.',FLORA+'zwarte_den/',
 [L('Loxia curvirostra','Kegelzaden',ALL,'Kan bij geschikte kegels en een gunstig zaadaanbod dennenzaden losmaken.'),L('Dendrocopos major','Kegelzaden',WINTER,'Kan geschikte dennenkegels vastklemmen en openen om de zaden te eten.')])
add('Prunus domestica','Pruim','European plum','Boom','Pruimenbomen leveren bloesem, blad en later zachte steenvruchten. Rijpe of beschadigde vruchten kunnen in een vogelvriendelijke boomgaard voedsel bieden.',
 'Ovale bladeren hebben een gekartelde tot gezaagde rand.|Witte bloemen verschijnen in het voorjaar, vaak rond het uitlopen van het blad.|De vlezige steenvruchten verschillen sterk in kleur, vorm en grootte tussen rassen.',
 'Kerspruim, sleedoorn en kruisingen kunnen erop lijken. Vruchten en groeiwijze samen zijn nuttiger dan alleen een blad.',
 [S('Voorjaar',[3,4,5],'De witte bloei valt op in boomgaarden en tuinen.'),S('Zomer en nazomer',[7,8,9],'Vruchten rijpen afhankelijk van ras en weer; gevallen fruit kan vogels aantrekken.')],
 'Een oud cultuurgewas dat in veel delen van de wereld wordt geteeld. In België en Nederland vooral in tuinen en boomgaarden, soms verwilderd.',WIKI+'Prunus_domestica',
 [L('Turdus merula','Vruchten',[7,8,9],'Kan rijpe, opengebarsten of gevallen pruimen eten.'),L('Cyanistes caeruleus','Insecten',GROW,'Kan in een onbespoten, gevarieerde boomgaard ongewervelden tussen het blad zoeken.')])
add('Prunus mahaleb','Weichselboom','St Lucie cherry','Boom of struik','Weichselboom draagt kleine witte bloemen en later donkere steenvruchten. In een passende bosrand kunnen de vruchten en dichte takken vogels aantrekken.',
 'Kleine, breed eironde tot bijna ronde bladeren hebben een fijn getande rand.|Witte bloemen staan in korte trossen of schermachtige groepen.|Kleine steenvruchten worden bij rijpheid donker tot zwart.',
 'Zoete kers heeft doorgaans grotere, langwerpiger bladeren en grotere vruchten. Bekijk bloemen, blad en vruchtgrootte samen.',
 [S('Voorjaar',[4,5],'Witte bloeiwijzen trekken insecten aan.'),S('Zomer',[6,7,8],'Kleine donkere steenvruchten rijpen aan de twijgen.')],
 'Van nature in delen van Europa, noordelijk Afrika en westelijk Azië, vooral op warme kalkrijke plaatsen. In de Lage Landen lokaal aangeplant of verwilderd.',WIKI+'Prunus_mahaleb',
 [L('Turdus merula','Vruchten',[6,7,8],'Kan rijpe kleine steenvruchten benutten wanneer die beschikbaar zijn.'),L('Sylvia atricapilla','Vruchten en dekking',[6,7,8,9],'Kan vruchten en beschutting vinden in een gevarieerde struikrijke rand.')])
add('Amelanchier lamarckii','Amerikaans krentenboompje','Juneberry','Struik','Amerikaans krentenboompje bloeit uitbundig wit en draagt later kleine donkere vruchten. Vogels kunnen de rijpe vruchten snel vinden, soms nog voor je ze zelf opmerkt.',
 'Ovale bladeren hebben een fijne gezaagde rand en lopen vaak koperkleurig uit.|Witte bloemen met smalle kroonbladen staan in losse trosjes.|Kleine besachtige vruchten kleuren van rood naar donkerpaars tot zwart.',
 'Andere krentenboompjes en kruisingen kunnen sterk lijken. De soortnaam kan bij aangeplante cultivars onzeker zijn.',
 [S('Voorjaar',[4,5],'De witte bloemen verschijnen samen met het jonge blad.'),S('Zomer',[6,7],'De donker rijpende vruchten vormen een tijdelijk voedselaanbod.')],
 'Een uit Noord-Amerika afkomstige, veel aangeplante soortgroep. In België en Nederland ook verwilderd, onder meer in bosranden op zandgrond.',FLORA+'amerikaans_krentenboompje/',
 [L('Turdus merula','Vruchten',[6,7],'Kan rijpe krenten van de takken plukken.'),L('Sylvia atricapilla','Vruchten',[6,7,8],'Kan zachte, rijpe vruchten in struikrijke tuinen en bosranden benutten.')])
add('Hippophae rhamnoides','Duindoorn','Sea buckthorn','Struik','Duindoorn vormt stekelig struweel met smalle zilverige bladeren. De vrouwelijke struiken kunnen zeer veel oranje vruchten dragen die in herfst en winter vogels aantrekken.',
 'Smalle bladeren zijn groenig tot grijs bovenaan en zilverachtig onderaan.|De stijve takken dragen stevige doorns.|Oranje vruchten staan dicht tegen de takken op vrouwelijke struiken.',
 'Wilgen hebben geen dichte trossen oranje vruchten. Niet elke duindoorn draagt fruit: mannelijke en vrouwelijke bloemen zitten op verschillende planten.',
 [S('Voorjaar en zomer',[4,5,6,7],'Stekelig struweel geeft beschutting en later ontwikkelen de vruchten zich.'),S('Najaar en winter',WINTER,'Rijpe oranje vruchten kunnen voedsel bieden, afhankelijk van aanbod en vogelbezoek.')],
 'Grote delen van Europa en Azië. In België en Nederland vooral karakteristiek voor kalkrijke kustduinen; ook aangeplant buiten de kust.',FLORA+'duindoorn/',
 [L('Turdus pilaris','Vruchten',WINTER,'Kan in duinstruweel op rijpe duindoornvruchten foerageren.'),L('Turdus iliacus','Vruchten',WINTER,'Kan het seizoensaanbod aan vruchten in duindoornstruweel benutten.'),L('Turdus merula','Vruchten en dekking',ALL,'Kan vruchten eten en in dicht, stekelig struweel schuilen.')])
add('Lonicera periclymenum','Wilde kamperfoelie','Honeysuckle','Klimplant','Wilde kamperfoelie slingert met houtige stengels door struiken en bosranden. De geurende bloemen trekken insecten; later kunnen rode bessen en dichte ranken vogels interesseren.',
 'Ovale bladeren staan tegenover elkaar aan windende stengels.|Lange, tweelippige bloemen zijn roomwit tot geel en soms rood aangelopen.|Groepjes rode bessen volgen op de bloemen.',
 'Rode kamperfoelie groeit als een rechtopstaande struik en draagt bloemen en vruchten vaak per twee. Tuinkamperfoelies kunnen sterk verschillen.',
 [S('Lente en zomer',[5,6,7,8],'De bloemen geuren vooral in de avond en worden onder meer door nachtvlinders bezocht.'),S('Nazomer en herfst',[8,9,10],'Rode vruchten rijpen tussen de ranken.')],
 'Westelijk en midden-Europa en aangrenzende gebieden. In België en Nederland inheems in bossen, houtkanten en struweel.',FLORA+'wilde_kamperfoelie/',
 [L('Sylvia atricapilla','Vruchten',[8,9,10],'Kan rijpe bessen in een gevarieerde bosrand benutten.'),L('Turdus merula','Beschutting',ALL,'Kan dichte ranken tussen struiken als dekking gebruiken.')])
add('Lonicera xylosteum','Rode kamperfoelie','Fly honeysuckle','Struik','Rode kamperfoelie is een lage tot middelhoge struik met zachte bladeren en rode bessen in paren. In een gemengde haag kan de struik beschutting en seizoensvoedsel bieden.',
 'Zacht behaarde, ovale bladeren staan tegenover elkaar.|Kleine geelwitte, tweelippige bloemen groeien meestal per twee vanuit een bladoksel.|Ronde rode bessen staan vaak in herkenbare paren.',
 'Wilde kamperfoelie klimt met windende stengels. Verschillende aangeplante struikkamperfoelies kunnen op rode kamperfoelie lijken.',
 [S('Voorjaar en zomer',[5,6,7],'Bloemen en blad dragen bij aan een gevarieerde struiklaag.'),S('Nazomer',[7,8,9],'Rode vruchten rijpen, terwijl de struik dicht in blad staat.')],
 'Europa en delen van Azië. In de Lage Landen plaatselijk inheems op kalkrijke bosbodems en daarnaast aangeplant.',FLORA+'rode_kamperfoelie/',
 [L('Sylvia atricapilla','Vruchten',[7,8,9],'Kan rijpe kleine bessen in gemengd struweel eten.'),L('Erithacus rubecula','Beschutting',ALL,'Kan een dichte lage struiklaag gebruiken als dekking en om eronder naar ongewervelden te zoeken.')])
add('Erica tetralix','Gewone dophei','Cross-leaved heath','Dwergstruik','Gewone dophei hoort bij vochtige heide en veenranden. De lage vegetatie levert vooral structuur en een plek waar insecteneters prooien kunnen zoeken.',
 'Kleine naaldachtige blaadjes staan meestal in kransen van vier.|De bladranden rollen naar onderen om.|Roze, urnvormige bloemen staan in dichte groepjes aan de toppen.',
 'Struikhei heeft kleine schubachtige blaadjes en andere, minder bolle bloemen. Dophei groeit meestal op vochtigere plekken.',
 [S('Lente en zomer',[5,6,7,8],'De lage heidevegetatie groeit en roze bloemen trekken insecten.'),S('Najaar en winter',[9,10,11,12,1,2],'De dwergstruik blijft structuur bieden in het open heidelandschap.')],
 'Vooral Atlantisch Europa. In België en Nederland op natte, voedselarme zure bodem in heide- en veengebieden.',FLORA+'gewone_dophei/',
 [L('Saxicola rubicola','Heidevegetatie',[3,4,5,6,7,8,9],'Kan een afwisselend heidelandschap met lage struiken en open plekken gebruiken om insecten te zoeken.'),L('Anthus pratensis','Open vegetatie',[3,4,5,6,7,8,9],'Kan in open, structuurrijke natte heide naar ongewervelden zoeken; het landschap is belangrijker dan één plant.')])
add('Myrica gale','Wilde gagel','Bog myrtle','Struik','Wilde gagel groeit in vochtige, voedselarme heide- en veengebieden. De struik geeft lage dekking en kan samen met ruigtekruiden en wilgen een gevarieerde oeverzone vormen.',
 'Omgekeerd eironde bladeren zijn vooral naar de top toe getand.|Blad en knoppen dragen harskliertjes en hebben een opvallende geur.|Glanzende bruine twijgen dragen vroeg in het voorjaar korte katjes.',
 'Wilgen missen doorgaans de combinatie van harsgeur en vooral aan de top getande bladeren. Let op de bladstand en knoppen.',
 [S('Voorjaar',[3,4,5],'Katjes verschijnen voor het blad en jonge scheuten lopen uit.'),S('Zomer en nazomer',[6,7,8,9],'De dichte lage struiklaag biedt beschutting en een plek om ongewervelden te zoeken.')],
 'Koele delen van het noordelijk halfrond. In België en Nederland plaatselijk op natte, zure, voedselarme grond.',FLORA+'wilde_gagel/',
 [L('Phylloscopus trochilus','Struweel',[4,5,6,7,8],'Kan in gevarieerd laag struikgewas rond natte heide naar ongewervelden zoeken.'),L('Saxicola rubicola','Uitkijkplaats',[3,4,5,6,7,8,9],'Kan boven de lage vegetatie uitstekende takken als uitkijkpost gebruiken in geschikt open terrein.')])
add('Cornus mas','Gele kornoelje','Cornelian cherry','Struik','Gele kornoelje bloeit geel aan nog kale takken en draagt later rode, langwerpige vruchten. Zowel de struikstructuur als het seizoensvoedsel kan vogels helpen.',
 'Kleine gele bloemen staan vroeg in het jaar in groepjes aan kale twijgen.|Ovale bladeren staan tegenover elkaar en hebben duidelijk gebogen zijnerven.|Rijpe vruchten zijn rood en langwerpig met één harde steen.',
 'Rode kornoelje bloeit later met witte bloemen en draagt donkere vruchten. Bladeren van beide soorten kunnen sterk op elkaar lijken.',
 [S('Late winter en voorjaar',[2,3,4],'Gele bloei verschijnt voor het blad en kan vroege insecten aantrekken.'),S('Nazomer en herfst',[8,9,10],'Rode vruchten rijpen in de dichte kroon.')],
 'Midden- en Zuid-Europa en aangrenzend westelijk Azië. In de Lage Landen lokaal inheems op kalkrijke plekken en veel aangeplant.',FLORA+'gele_kornoelje/',
 [L('Turdus merula','Vruchten',[8,9,10],'Kan rijpe, bereikbare vruchten eten.'),L('Erithacus rubecula','Beschutting',ALL,'Kan een dichte struiklaag en het strooisel eronder gebruiken als dekking en foerageerplek.')])
add('Viburnum lantana','Wollige sneeuwbal','Wayfaring tree','Struik','Wollige sneeuwbal heeft dikke, behaarde bladeren en vruchttrossen die van rood naar zwart verkleuren. De struik past vooral bij kalkrijke bosranden en hagen.',
 'Ovale, gezaagde bladeren zijn sterk gerimpeld en onderaan dicht grijs behaard.|Jonge twijgen en knoppen zijn wollig behaard.|Vruchttrossen kunnen tegelijk rode en al zwarte vruchten dragen.',
 'Gelderse roos heeft gelobde bladeren en rode rijpe vruchten. Wollige sneeuwbal heeft ongelobde, veel sterker behaarde bladeren.',
 [S('Voorjaar en zomer',[5,6,7],'Roomwitte bloeiwijzen verschijnen boven het behaarde blad.'),S('Nazomer en herfst',[8,9,10],'Vruchten kleuren van rood naar zwart en kunnen vogels aantrekken.')],
 'Vooral midden- en Zuid-Europa en aangrenzende gebieden. In België plaatselijk inheems; in Nederland hoofdzakelijk aangeplant of verwilderd.',WT+'wayfaring-tree/',
 [L('Turdus merula','Vruchten',[8,9,10],'Kan rijpe vruchten uit geschikte struiken plukken.'),L('Sylvia atricapilla','Vruchten en dekking',[8,9,10],'Kan het najaarsaanbod van vruchten en dichte takken benutten.')])
add('Deschampsia cespitosa','Ruwe smele','Tufted hair-grass','Gras','Ruwe smele vormt stevige pollen met hoge, luchtige bloeipluimen. In vochtig grasland zijn vooral de afwisseling tussen pollen, lage vegetatie en open bodem van belang voor vogels.',
 'Dichte, stijve pollen bestaan uit ruw aanvoelende bladeren met duidelijke ribben.|Fijne pluimen steken hoog boven de pol uit en spreiden zich tijdens de bloei.|Aan de overgang van bladschijf naar schede zit een opvallend lang tongetje.',
 'Bochtige smele heeft veel fijnere bladeren en groeit meestal op drogere, zuurdere plekken. Voor grasdeterminatie zijn kleine details belangrijk.',
 [S('Voorjaar en zomer',[5,6,7,8],'De hoge pluimen verschijnen en ongewervelden leven tussen het gras.'),S('Herfst en winter',[9,10,11,12,1,2],'Pollen en oude stengels blijven structuur geven waar niet alles wordt gemaaid.')],
 'Wijdverspreid in gematigde en koelere streken. In België en Nederland op vochtige graslanden, in open bossen en langs water.',FLORA+'ruwe_smele/',
 [L('Anthus pratensis','Foerageergebied',[3,4,5,6,7,8,9],'Kan in een open, niet te dichte graslandmozaïek rond pollen naar ongewervelden zoeken.'),L('Schoeniclus schoeniclus','Dekking',ALL,'Kan structuurrijke vochtige ruigte met grassen als dekking en foerageergebied benutten.')])
add('Festuca rubra','Rood zwenkgras','Red fescue','Gras','Rood zwenkgras is een fijnbladig gras van uiteenlopende graslanden, duinen en soms zilte plekken. Voor vogels zijn zaadaanbod en een open, gevarieerde grasstructuur van belang.',
 'Vegetatieve scheuten dragen zeer smalle, vaak opgerolde borstelvormige bladeren.|De bloeistengels dragen een smalle tot losse pluim, soms rood aangelopen.|Planten vormen pollen of losse zoden, afhankelijk van ondersoort en standplaats.',
 'De groep bevat meerdere ondersoorten en lijkt op andere fijnbladige zwenkgrassen. Een exacte naam vraagt vaak een loep en extra kenmerken.',
 [S('Voorjaar en zomer',[5,6,7],'Bloeipluimen ontwikkelen kleine graszaden.'),S('Nazomer en herfst',[8,9,10],'Waar vegetatie niet te snel wordt gemaaid kunnen zaden langer beschikbaar blijven.')],
 'Wijdverspreid op het noordelijk halfrond en elders ingevoerd. In België en Nederland algemeen in graslanden, bermen en kustgebieden.',FLORA+'rood_zwenkgras/',
 [L('Linaria cannabina','Graszaden',[6,7,8,9,10],'Kan kleine graszaden benutten waar die in een open vegetatie bereikbaar zijn.'),L('Anthus pratensis','Foerageergebied',[3,4,5,6,7,8,9],'Kan in geschikt kort en afwisselend grasland naar ongewervelden zoeken.')])
add('Achillea millefolium','Duizendblad','Yarrow','Kruid','Duizendblad heeft fijn geveerd blad en platte witte bloemgroepen. Het is vooral een onderdeel van bloemrijke vegetatie waar insecteneters voedsel kunnen zoeken.',
 'Het langwerpige blad is zeer fijn verdeeld en lijkt op een zachte veer.|Veel kleine bloemhoofdjes staan samen in vrij vlakke tuilen.|Bloemen zijn meestal wit, soms lichtroze.',
 'Wilde peen heeft echte schermen en anders gevormd blad. Siercultivars van duizendblad kunnen sterk afwijken in bloemkleur.',
 [S('Voorjaar en zomer',[5,6,7,8],'De bloei trekt uiteenlopende kleine insecten aan.'),S('Nazomer en herfst',[9,10],'Late bloei en oude stengels houden de berm of ruigte gevarieerd.')],
 'Grote delen van het noordelijk halfrond en elders ingevoerd. In België en Nederland algemeen in bermen, graslanden en ruigten.',FLORA+'duizendblad/',
 [L('Saxicola rubicola','Insecten',[4,5,6,7,8,9],'Kan in bloemrijke, open vegetatie met uitkijkposten op insecten jagen; de hele vegetatie telt.'),L('Curruca communis','Ruigte',[4,5,6,7,8],'Kan in een mengsel van hoge kruiden en lage struiken naar ongewervelden zoeken.')])
add('Filipendula ulmaria','Moerasspirea','Meadowsweet','Kruid','Moerasspirea vormt hoge, roomwit bloeiende groepen op vochtige grond. De ruigte biedt insecten en beschutting, vooral als er ook open plekken en andere oeverplanten aanwezig zijn.',
 'Geveerde bladeren dragen grotere getande deelblaadjes met kleine deelblaadjes ertussen.|Het eindblaadje is groter en vaak drie- tot vijflobbig.|Roomwitte, fijn vertakte bloeipluimen staan boven de bladeren.',
 'Knolspirea heeft fijner gedeeld blad en groeit meestal droger. Moerasspirea heeft geen echte bloemschermen zoals veel schermbloemigen.',
 [S('Lente en zomer',[5,6,7,8],'Hoge bloeipluimen trekken insecten aan in vochtige ruigten.'),S('Herfst en winter',[9,10,11,12,1,2],'Ongemaaide stengels geven dekking en dragen bij aan ruigtestructuur.')],
 'Europa en grote delen van westelijk Azië. In België en Nederland langs water, in natte hooilanden en vochtige ruigten.',FLORA+'moerasspirea/',
 [L('Acrocephalus schoenobaenus','Oeverruigte',[4,5,6,7,8],'Kan een gemengde oevervegetatie van hoge kruiden, riet en lage struiken gebruiken om ongewervelden te zoeken.'),L('Schoeniclus schoeniclus','Beschutting',ALL,'Kan in vochtige, structuurrijke ruigte dekking en foerageerruimte vinden.')])
add('Lythrum salicaria','Grote kattenstaart','Purple loosestrife','Kruid','Grote kattenstaart kleurt natte oevers en ruigten paars. De hoge bloeistengels brengen structuur in een insectenrijke oevervegetatie.',
 'Langwerpige, bijna zittende bladeren staan tegenover elkaar of in kransen.|De stevige stengels zijn kantig.|Paarse bloemen staan in dichte kransen die samen lange aarachtige bloeiwijzen vormen.',
 'Wilgenroosjes hebben doorgaans vier kroonbladen en andere vruchten. Grote kattenstaart heeft meestal zes kroonbladen per bloem.',
 [S('Lente en zomer',[6,7,8],'De paarse bloei trekt insecten aan boven de natte oevervegetatie.'),S('Nazomer en herfst',[9,10],'Zaaddozen en oude stengels blijven staan waar de oever niet volledig wordt gemaaid.')],
 'Europa, Azië en noordelijk Afrika; elders ook ingevoerd. In België en Nederland op vochtige tot natte bodems en langs zoet water.',FLORA+'grote_kattenstaart/',
 [L('Acrocephalus schoenobaenus','Oeverruigte',[4,5,6,7,8],'Kan tussen gemengde hoge oeverplanten naar kleine ongewervelden zoeken.'),L('Schoeniclus schoeniclus','Beschutting',ALL,'Kan een afwisselende oeverzone met hoge kruiden als dekking en foerageergebied gebruiken.')])
add('Trifolium pratense','Rode klaver','Red clover','Kruid','Rode klaver brengt ronde roze bloemhoofdjes in graslanden en bermen. De bloemen trekken bestuivers; later kunnen kleine zaden deel uitmaken van het aanbod voor zaadeters.',
 'Elk blad bestaat uit drie ovale deelblaadjes, vaak met een lichte V-vormige vlek.|Ronde tot eivormige bloemhoofdjes bestaan uit veel roze tot roodpaarse vlinderbloemen.|De plant groeit rechtop of schuin opstijgend, anders dan de kruipende witte klaver.',
 'Witte klaver heeft meestal witte bloemen en kruipende stengels. Basterdklaver heeft lichtere bloemhoofdjes en andere groeikenmerken.',
 [S('Lente en zomer',[5,6,7,8],'Roze bloemhoofdjes bieden nectar aan onder meer hommels.'),S('Nazomer en herfst',[8,9,10],'Uitgebloeide hoofdjes kunnen zaden dragen als de vegetatie mag uitrijpen.')],
 'Van nature Europa en aangrenzende delen van Azië en noordelijk Afrika; als voedergewas wereldwijd verspreid. In België en Nederland algemeen in graslanden en bermen.',FLORA+'rode_klaver/',
 [L('Linaria cannabina','Zaden',[7,8,9,10],'Kan kleine zaden in een gevarieerde, open en zaadrijke grasvegetatie benutten.'),L('Chloris chloris','Zaden',[7,8,9,10],'Kan beschikbare kleine zaden in kruidenrijke randen zoeken.')])

def build(root=ROOT):
    previous=json.loads((root/'Docs/Data/NaturePlantsCuratedV9.json').read_text())
    world=json.loads((root/'BirdingCompanion/Resources/WorldSpeciesCatalog.json').read_text())
    birds={b['scientificName']:b for b in world}
    result=list(previous);audit=[]
    if len(ROWS)!=25:raise ValueError('Expected exactly 25 new plants')
    bird_profiles = {'Regulus regulus':'goldcrest','Periparus ater':'coal-tit','Loxia curvirostra':'crossbill','Chloris chloris':'greenfinch','Turdus merula':'blackbird','Saxicola rubicola':'stonechat','Curruca communis':'whitethroat'}
    for i,entry in enumerate(ROWS):
        plant_id='nature:'+entry['latin'].lower().replace(' ','-')
        atlas='nature-v10-atlas-'+str(i//2+1).zfill(2)
        y=(i%2)/2
        regions={role:dict(x=column/3,y=y,width=1/3,height=1/2) for column,role in enumerate(['leaf','dynamic','study'])}
        sources=[dict(title=('Woodland Trust' if 'woodlandtrust' in entry['source'] else 'Flora van Nederland' if 'floravannederland' in entry['source'] else 'RHS' if 'rhs.org.uk' in entry['source'] else 'Garden Organic' if 'gardenorganic' in entry['source'] else 'Wikipedia' if 'wikipedia.org' in entry['source'] else 'The Wildlife Trusts')+' · '+entry['english'],url=entry['source'])]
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
    report=dict(addedPlants=25,totalPlants=len(result),addedBirdLinks=sum(len(p['relations']) for p in result[len(previous):]),totalBirdLinks=sum(len(p['relations']) for p in result),plants=audit,notes=['Original 80 entries are retained exactly.','Species-explicit refers to the source naming the bird or its unambiguous common name. Ecological-context links are manually curated conditional habitat/foraging associations, not observed records or claims of exclusive host use.','No links inferred automatically from the broad EltonTraits food classes.','Texts are original Dutch summaries; no external photos or illustrations are copied.'])
    return result,report

def main():
    result,report=build()
    (ROOT/'BirdingCompanion/Resources/NatureElements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'Docs/NaturePlantExpansionV10_20261230.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ['plants','notes']})

if __name__=='__main__':main()
