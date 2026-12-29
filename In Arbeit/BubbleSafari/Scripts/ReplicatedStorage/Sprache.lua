-- Bubble Safari: Sprache (ModuleScript). Das Spiel ist auf Deutsch geschrieben, dieses Woerterbuch macht daraus Englisch.
-- Neue Texte: einfach unten eine Zeile "deutsch => englisch" ergaenzen. {n} = beliebiger Teil, {#n} = Zahl, {n:t} = Teil wird selbst uebersetzt.
-- Texte mit " · " werden Stueck fuer Stueck uebersetzt. GROSSGESCHRIEBENE Fassungen gehen von allein. Anzeige: Uebersetzer.client.lua
local M = {}

local WOERTER = [[
Blumenwiese => Flower Meadow
Pilzwald => Mushroom Forest
Sumpf => Swamp
Wüstenoase => Desert Oasis
Schneegipfel => Snowy Peaks
Kristallhöhle => Crystal Cave
Vulkan => Volcano
Gruselwald => Spooky Forest
Gewitterberge => Storm Mountains
Tiefsee => Deep Sea
Tiefsee-Graben => Deep Sea Trench
Verwüstete Ruinen => Ruined Temple
Ruinen => Ruins
Gewöhnlich => Common
Ungewöhnlich => Uncommon
Selten => Rare
Episch => Epic
Legendär => Legendary
Mythisch => Mythic
Kosmisch => Cosmic
Geheim => Secret
Ewig => Eternal
Göttlich => Divine
Wiesenhase => Meadow Bunny
Blütenlamm => Blossom Lamb
Blumenigel => Flower Hedgehog
Pusteblumen-Fuchs => Dandelion Fox
Blütenhirsch => Blossom Deer
Rosenpfau => Rose Peacock
Frühlings-Einhorn => Spring Unicorn
Moosmaus => Moss Mouse
Fliegenpilz-Kröte => Toadstool Toad
Pilzhut-Waschbär => Mushroom Raccoon
Moos-Dachs => Moss Badger
Glimmer-Eule => Glimmer Owl
Pilzkönig-Bär => Mushroom King Bear
Wurzelgeist-Elch => Root Spirit Moose
Seerosen-Frosch => Lily Pad Frog
Schilf-Ente => Reed Duck
Moos-Schildkröte => Moss Turtle
Nebelotter => Mist Otter
Seerosen-Krokodil => Lily Pad Crocodile
Irrlicht-Reiher => Wisp Heron
Nebelschlange => Mist Serpent
Fennek => Fennec Fox
Kamel => Camel
Chamäleon => Chameleon
Wüstenschildkröte => Desert Tortoise
Karakal => Caracal
Panzer-Skorpion => Armored Scorpion
Sphinx-Katze => Sphinx Cat
Pinguin => Penguin
Schneeeule => Snowy Owl
Polarfuchs => Arctic Fox
Robbe => Seal
Schneeleopard => Snow Leopard
Eis-Rentier => Ice Reindeer
Yeti => Yeti
Kristallmaus => Crystal Mouse
Leucht-Fledermaus => Glow Bat
Edelstein-Schildkröte => Gemstone Turtle
Kristall-Echse => Crystal Lizard
Kristallwolf => Crystal Wolf
Kristallmotte => Crystal Moth
Kristalldrache => Crystal Dragon
Lava-Salamander => Lava Salamander
Magma-Käfer => Magma Beetle
Flammenschlange => Flame Snake
Feuerwolf => Fire Wolf
Magma-Raptor => Magma Raptor
Obsidian-Nashorn => Obsidian Rhino
Phönix => Phoenix
Kürbis-Fledermaus => Pumpkin Bat
Laternen-Ratte => Lantern Rat
Geister-Eule => Ghost Owl
Schattenwolf => Shadow Wolf
Fluch-Baumbär => Cursed Tree Bear
Geisterpferd => Ghost Horse
Skelett-Hirsch => Skeleton Stag
Sturmfalke => Storm Falcon
Blitz-Igel => Lightning Hedgehog
Donner-Widder => Thunder Ram
Blitz-Panther => Lightning Panther
Sturm-Stier => Storm Bull
Donnerdrache => Thunder Dragon
Wolken-Greif => Cloud Griffin
Leucht-Krabbe => Glow Crab
Stachel-Kugelfisch => Spiky Pufferfish
Korallen-Schildkröte => Coral Turtle
Riesenaal => Giant Eel
Stachel-Seedrache => Spiked Sea Dragon
Panzerhai => Armored Shark
Krake => Kraken
Stein-Skarabäus => Stone Scarab
Tempel-Affe => Temple Monkey
Mumien-Schakal => Mummy Jackal
Gargoyle => Gargoyle
Skelett-Schlachtross => Skeleton Warhorse
Steinwächter-Titan => Stone Guardian Titan
Ketten-Steinlöwe => Chained Stone Lion
Schattenkatze => Shadow Cat
Riss-Rochen => Rift Ray
Vielaugen-Spinne => Many-Eyed Spider
Void-Wurm => Void Worm
Void-Hirsch => Void Stag
Sternenfresser-Wal => Star Eater Whale
Void-Behemoth => Void Behemoth
Lebkuchen-Affe => Gingerbread Monkey
Geschenk-Mimik => Gift Mimic
Krampus-Ziege => Krampus Goat
Zucker-Säbelzahn => Candy Sabertooth
Frost-Mammut => Frost Mammoth
Frost-Zerberus => Frost Cerberus
Kernseife => Basic Soap
Honigseife => Honey Soap
Minzseife => Mint Soap
Wiesenseife => Meadow Soap
Rosenseife => Rose Soap
Lavendelseife => Lavender Soap
Herbstseife => Autumn Soap
Sternenseife => Star Soap
Eisseife => Ice Soap
Ozeanseife => Ocean Soap
Rubinseife => Ruby Soap
Smaragdseife => Emerald Soap
Königsseife => Royal Soap
Regenbogenseife => Rainbow Soap
Galaxieseife => Galaxy Soap
Holz-Gerät => Wooden Trainer
Kupfer-Gerät => Copper Trainer
Pilz-Gerät => Mushroom Trainer
Eis-Gerät => Ice Trainer
Königs-Gerät => Royal Trainer
Lava-Gerät => Lava Trainer
Kristall-Gerät => Crystal Trainer
Overcharge-Gerät => Overcharge Trainer
Cosmic-Gerät => Cosmic Trainer
Divine-Gerät => Divine Trainer
Gold => Gold
Frost => Frost
Blitz => Lightning
Lava => Lava
Galaxie => Galaxy
Regenbogen => Rainbow
GROSS => BIG
RIESIG => HUGE
Groß => Big
Riesig => Huge
GUT => GOOD
SCHWACH => WEAK
PERFEKT! => PERFECT!
PERFEKT => PERFECT
Tiere => Pets
Seifen => Soaps
Geräte => Trainers
Index => Index
Tier-Index => Pet Index
Seifenladen => Soap Shop
Geräteladen => Trainer Shop
Optionen => Settings
Einstellungen => Settings
Tierschau => Pet Show
Chancen => Odds
Täglich => Daily
Geld => Cash
Glück => Luck
Stärke => Power
Pässe => Passes
Glücks-Puster => Lucky Blows
Super-Puster => Super Blow
Winterkugel => Winter Globe
Hier pusten! => Blow here!
Spielzeit => Playtime
Top-Spender => Top Spenders
Top-Safaris => Top Safaris
Zurück => Back
Zum Anfang => To the start
Unbekannt => Unknown
Noch niemand => Nobody yet
Freies Grundstück => Free Plot
Höchste Stufe => Max level
Voll ausgebaut => Fully upgraded
Gehege => Pen
Seifen ansehen => View soaps
Geräte ansehen => View trainers
Index ansehen => View index
Gehege vergrößern => Upgrade pen
Alle Grundstücke sind belegt. => All plots are taken.
Speichern ist gerade nicht möglich – dein Fortschritt wird nicht gesichert. => Saving is not available right now – your progress will not be saved.
Deine Daten konnten nicht geladen werden. Bitte versuche es gleich noch einmal. => Your data could not be loaded. Please try again in a moment.
Nicht genug Geld! => Not enough cash!
Ferne Welten laden noch, gleich geht es los! => Distant worlds are still loading, almost ready!
Warte, bis deine Blase zurück ist. => Wait until your bubble is back.
Super! Dein Tier verdient jetzt Geld für dich. => Great! Your pet is now earning cash for you.
Rucksack voll! => Backpack full!
Die besten Tiere stehen jetzt im Gehege! => Your best pets are now in the pen!
Tiere im Gehege kannst du nicht tragen. => You can't carry pets that are in the pen.
Das ist nicht dein Grundstück. => This is not your plot.
Dein Gehege ist schon voll ausgebaut! => Your pen is already fully upgraded!
Noch nicht bereit. => Not ready yet.
Ungültig. => Invalid.
Stell dich auf den Wurfplatz. => Stand on the blowing spot.
Rucksack voll! Verkaufe Tiere über den Knopf „Tiere“ oder stelle sie ins Gehege. => Backpack full! Sell pets with the "Pets" button or put them in your pen.
Super-Puster bereit! Geh zum Wurfplatz. => Super Blow ready! Go to the blowing spot.
Geschenk verschickt! => Gift sent!
Der Spieler ist nicht mehr da. => That player has left.
In deiner Region nicht verfügbar. => Not available in your region.
Das Event ist vorbei. => The event is over.
Bald verfügbar! => Coming soon!
Speichern geht gerade nicht, bitte kauf später. => Saving is not working right now, please buy later.
Dein letzter Kauf wird noch verbucht. Warte kurz. => Your last purchase is still being processed. Please wait.
Rucksack voll! Mach erst einen Platz frei. => Backpack full! Free up a slot first.
+1 Gratis-Kugel! Morgen gibt es die nächste. => +1 free globe! Come back tomorrow for the next one.
Nicht so schnell! => Not so fast!
Du hast keine Kugel. => You have no globes.
Raus aus dem Gehege => Take out of pen
Ins Gehege => Put in pen
Gesperrt => Locked
Verkaufen => Sell
Weglegen => Put away
In die Hand => Hold
Beste aufstellen => Place best
Im Gehege => In pen
Rucksack => Backpack
Raus => Take out
Rucksack-Wert => Backpack value
Gesperrte Tiere werden nie verkauft. => Locked pets are never sold.
Dein Rucksack ist leer – puste ein paar Blasen! => Your backpack is empty – blow some bubbles!
Sicher? => Sure?
Ausgerüstet => Equipped
Ausrüsten => Equip
Kaufen => Buy
Meine Tiere => My pets
Puste ins Horn! => Blow the horn!
HALT => STOP
Neues Gerät! => New trainer!
Kauf es im Geräteladen => Buy it in the Trainer Shop
STUFE ERHÖHT! => LEVEL UP!
Klick, Leertaste oder Tippen – triff die Mitte! => Click, Space or tap – hit the center!
Verlassen (Q) => Leave (Q)
Verlassen => Leave
MAX-Blase fliegt los! => MAX bubble takes off!
Fehler beim Pusten => Something went wrong while blowing
Fehler beim Öffnen => Something went wrong while opening
Belohnung => Reward
Erhalten! => Claimed!
Musik => Music
Fröhliche Musik im Hintergrund. Geräusche bleiben immer an. => Happy music in the background. Sound effects always stay on.
Schnelle Enthüllung => Fast reveal
Kürzer bei bekannten Tieren, die gewöhnlich oder ungewöhnlich sind. => Shorter for common and uncommon pets you already know.
Ruhige Kamera => Calm camera
Kein Wackeln, Kippen oder Zoomen bei Seifenblasen und Enthüllungen. => No shaking, tilting or zooming during bubbles and reveals.
Weniger Lichtblitze => Fewer flashes
Dämpft helle Blitze und Flackern bei Seifenblasen und Enthüllungen. => Softens bright flashes and flicker during bubbles and reveals.
Meine Tiere ausblenden => Hide my pets
Nur du siehst sie nicht mehr. Sie bleiben im Gehege und verdienen weiter Geld. => Only you stop seeing them. They stay in the pen and keep earning cash.
AN => ON
AUS => OFF
GEHEGE VERGRÖSSERT! => PEN UPGRADED!
Geh zum Trainingsplatz beim Tier-Index und stell dich auf eine Platte! => Go to the training area by the Pet Index and stand on a plate!
Stell dich vorne am Steg auf die goldene Linie und puste deine erste Blase! => Stand on the golden line at the end of the pier and blow your first bubble!
Klick dein Tier im Rucksack an und stell es ins Gehege! => Click your pet in the backpack and put it in the pen!
Mehr XP pro Pusten! => More XP per blow!
Aktiv => Active
Gekauft => Owned
Fängt neu an => Starts over
Geld und Stärke => Cash and power
Bleibt für immer => Yours forever
Alle Tiere, Seifen und Geräte => All pets, soaps and trainers
Du verlierst gar nichts! => You lose nothing!
Du hast alle Rebirths geschafft! => You finished every rebirth!
Sicher? Noch mal drücken! => Sure? Press again!
Bereit! => Ready!
Überspringen: Bald! => Skip: coming soon!
Geld für immer => cash forever
Gilt für deine Seife und Serie. Werte sind gerundet, die Summe kann leicht von 100 % abweichen. => Based on your soap and streak. Values are rounded, so the total may differ slightly from 100%.
Gehört dir => Owned
Nicht verfügbar => Not available
Bald! => Soon!
Endet in 1 Tag => Ends in 1 day
Vorbei => Over
Oben: Verdienst, gemessen an deinem besten normalen Tier => Top: earnings compared to your best normal pet
Unten: Chance je Kugel => Bottom: chance per globe
Öffnen! => Open!
Gratis-Kugel holen => Claim free globe
Gratis in … => Free in …
Reicht schon bis in die letzte Welt! => Already reaches the last world!
Ein Rebirth setzt sie zurück. => A rebirth resets it.
Verschenken => Gift
Wen möchtest du beschenken? => Who do you want to gift?
Gerade ist niemand sonst auf diesem Server.\nLade Freunde ein! => Nobody else is on this server right now.\nInvite some friends!
Für mich kaufen => Buy for myself
Tägliche Belohnung => Daily Reward
Du hast ein Geschenk! => You got a gift!
bereit => ready
Größe => Size
Verdienst => Earnings
Chance => Chance
NEU! => NEW!
Void => Void
Neu => New
Tippen zum Überspringen => Tap to skip
Tippen für weiter => Tap to continue
x2 Geld => x2 Cash
Für immer doppelt Geld von allen Tieren! => Double cash from all pets, forever!
x2 Glück => x2 Luck
Für immer mehr seltene und große Tiere! => More rare and big pets, forever!
x2 Stärke => x2 Power
Doppelte Erfahrung bei jedem Training. => Double XP from every training.
+10 Rucksack => +10 Backpack
20 statt 10 Plätze für deine Tiere. => 20 slots for your pets instead of 10.
Auto-Training => Auto Training
Trainiert überall, mit halbem Tempo. => Trains anywhere at half speed.
Glückstrank => Luck Potion
x2 Glück für 15 Minuten. => x2 Luck for 15 minutes.
3 Glückstränke => 3 Luck Potions
x2 Glück für 45 Minuten. => x2 Luck for 45 minutes.
Trainings-Boost => Training Boost
x2 Erfahrung für 15 Minuten. => x2 XP for 15 minutes.
Dein nächstes Tier ist episch oder besser! => Your next pet is epic or better!
1 Wurf => 1 Blow
Bündel => Bundle
Stapel => Stack
Berg => Pile
Schatztruhe => Treasure Chest
Kleiner Schub => Small Boost
Großer Schub => Big Boost
Mega-Schub => Mega Boost
1 Kugel => 1 Globe
Guter Wert => Good Value
Super Wert => Great Value
Bester Wert => Best Value
Entsperren => Unlock
Sperren => Lock
Schließen => Close
]]

local MUSTER = [[
Rucksack {n}/{m} => Backpack {n}/{m}
Gehege {#n} > {#m} Plätze => Pen {n} > {m} slots
Gehege {#n} Plätze => Pen {n} slots
Gehege {#n}/{#m} => Pen {n}/{m}
Gehege voll! ({n}) => Pen full! ({n})
Pustkraft {#n} / {#m} => Blow Power {n} / {m}
Pustkraft +{#n} => Blow Power +{n}
Pustkraft {#n} => Blow Power {n}
PUSTKRAFT {n} => BLOW POWER {n}
Pustkraft von {x}: {#n} => {x}'s blow power: {n}
Deine Pustkraft: {#n} => Your blow power: {n}
+{#n} Pustkraft! => +{n} Blow Power!
+{#n} Kraft => +{n} Power
Stufe {#n} – {#a}/{#b} => Level {n} – {a}/{b}
Stufe {#n} => Level {n}
Landet in: {a}>{b:t}</font> => Lands in: {a}>{b}</font>
{#n}X Glück => {n}X Luck
x{#n} Glück => x{n} Luck
x{#n} GLÜCK! => x{n} LUCK!
Serie x{#n} ({x}) => Streak x{n} ({x})
Serie x{#n} => Streak x{n}
Nicht genug Geld! ({n}) => Not enough cash! ({n})
{x:t} gekauft und ausgerüstet! => {x} bought and equipped!
{x:t} gekauft! => {x} bought!
Höchstens {#n} Event-Tiere passen ins Gehege. => Your pen fits at most {n} event pets.
{x:t} ist gesperrt – erst entsperren. => {x} is locked – unlock it first.
1 Tier verkauft: +{n} => 1 pet sold: +{n}
{#x} Tiere verkauft: +{n} => {x} pets sold: +{n}
{x:t} verkauft: +{n} => {x} sold: +{n}
Index {x:t} komplett! +{n} => {x} index complete! +{n}
Grundstück vergrößert! Platz für {#n} Tiere => Plot upgraded! Room for {n} pets
Platz für {#n} Tiere => Room for {n} pets
{x:t}: +{#n} Minuten! => {x}: +{n} minutes!
+{x:t}! Im Shop kannst du sie öffnen. => +{x}! Open them in the shop.
+{#n} Glücks-Puster! Geh zum Wurfplatz. => +{n} Lucky Blows! Go to the blowing spot.
{x:t} für immer! => {x} forever!
Geschenk an {x} verschickt! => Gift sent to {x}!
Geschenk von {x}! => Gift from {x}!
{x:t} ist jetzt aktiv. Danke! => {x} is now active. Thank you!
{x} kann gerade nichts bekommen. => {x} can't receive anything right now.
Das kannst du {x} nicht schenken. => You can't gift this to {x}.
{x} hat das schon. => {x} already has this.
x2 Glück für {#n} Minuten => x2 Luck for {n} minutes
Verkaufen {n} => Sell {n}
Alle verkaufen ({#n}) => Sell all ({n})
1 Tier verkaufen? Tippe noch einmal auf „Sicher?“. => Sell 1 pet? Tap "Sure?" again.
{#n} Tiere verkaufen? Tippe noch einmal auf „Sicher?“. => Sell {n} pets? Tap "Sure?" again.
{n} im Geräteladen => {n} in the Trainer Shop
Fang alle {#n} Tiere! => Catch all {n} pets!
Entdeckt  {n} => Discovered  {n}
Mutationen  {n} => Mutations  {n}
Endet in {#n} Tagen => Ends in {n} days
Endet in {n} => Ends in {n}
{a} XP pro Pusten => {a} XP per blow
Dir fehlen noch {n} => You still need {n}
Kauf zuerst das {x:t} => Buy the {x} first
Alle deine Tiere verdienen für immer x{#n} Geld => All your pets earn x{n} cash forever
Es fehlen noch {n} => You still need {n}
Überspringen  {n} => Skip  {n}
Jetzt (x{n}) => Now (x{n})
Mit Glück (x{n}) => With luck (x{n})
Größe jetzt:  Normal {n} => Size now:  Normal {n}
Größe mit Glück:  Normal {n} => Size with luck:  Normal {n}
GROSS {n} => BIG {n}
RIESIG {n} => HUGE {n}
{#n} Würfe => {n} Blows
+{#n} Würfe => +{n} Blows
+1 Wurf => +1 Blow
{#n} Kugeln => {n} Globes
+1 Kugel => +1 Globe
Deine Kugeln: {n} => Your globes: {n}
x{#n} Chance auf Legendär und besser pro Wurf => x{n} chance of Legendary and better per blow
Du hast noch {n} => You have {n} left
Tag {#n} geholt! => Day {n} claimed!
Tag {#n} holen => Claim day {n}
Tag {#n} => Day {n}
Glück {#n} Min => Luck {n} min
{#n}x an => {n}x on
Gratis in {n} => Free in {n}
Für {x} => For {x}
{x}s Safari => {x}'s Safari
{x:t}  x{#n} => {x}  x{n}
{x:t} x{#n} => {x} x{n}
{#n}% {x:t} => {n}% {x}
{x:t} ({y:t}) => {x} ({y})
]]

local function gross(t)
	return (string.upper(t):gsub("ä", "Ä"):gsub("ö", "Ö"):gsub("ü", "Ü"):gsub("ß", "SS"))
end
local function zeilen(t, f)
	for z in t:gmatch("[^\n]+") do
		local a, b = z:match("^(.-) => (.+)$")
		assert(a, "Sprache: Zeile ohne => : " .. z)
		f((a:gsub("\\n", "\n")), (b:gsub("\\n", "\n")))
	end
end

local wort = {}
zeilen(WOERTER, function(de, en) wort[de] = en end)
zeilen(WOERTER, function(de, en) if not wort[gross(de)] then wort[gross(de)] = string.upper(en) end end)

local muster = {}
zeilen(MUSTER, function(de, en)
	local m = { namen = {}, tief = {}, en = en }
	local p, ab = "^", 1
	while true do
		local a, b, zahl, name, tief = de:find("{(#?)(%w+)(:?t?)}", ab)
		p ..= de:sub(ab, (a or 0) - 1):gsub("%p", "%%%0")
		if not a then break end
		table.insert(m.namen, name)
		m.tief[name] = tief == ":t"
		p ..= if zahl == "#" then "([%d%.,]+%a*)" else "(.-)"
		ab = b + 1
	end
	m.p = p .. "$"
	table.insert(muster, m)
end)

M.fehlt = {} -- nur zum Testen: Texte mit Woertern, fuer die es keine Zeile gibt
local MUTATION = { "Gold", "Frost", "Blitz", "Lava", "Galaxie", "Regenbogen" }
local englisch

local function suchen(t)
	if wort[t] then return wort[t] end
	for _, m in MUTATION do -- "Lava-Kristallwolf"
		for _, v in { m, gross(m) } do
			if t:sub(1, #v + 1) == v .. "-" and wort[t:sub(#v + 2)] then return wort[v] .. " " .. wort[t:sub(#v + 2)] end
		end
	end
	if t:find("·", 1, true) then
		local aus, ab = {}, 1
		while true do
			local a, b = t:find("%s*·%s*", ab)
			table.insert(aus, englisch(t:sub(ab, (a or 0) - 1)))
			if not a then break end
			table.insert(aus, t:sub(a, b))
			ab = b + 1
		end
		return table.concat(aus)
	end
	for _, m in muster do
		local f = { t:match(m.p) }
		if f[1] then
			local w = {}
			for i, n in m.namen do w[n] = if m.tief[n] then englisch(f[i]) else f[i] end
			return (m.en:gsub("{(%w+)}", w))
		end
	end
	M.fehlt[t] = true
	return t
end

englisch = function(t)
	if t:find("%a%a") or t:find("[\128-\255]") then t = suchen(t) end
	-- Kommazahlen: 1,5 -> 1.5 (1,000 bleibt)
	if t:find("%d,%d") then
		t = t:gsub("(%d),(%d+)", function(a, b) return if #b == 3 then nil else a .. "." .. b end)
	end
	return t
end

local merk, zahl = {}, 0
function M.englisch(t)
	local e = merk[t]
	if e then return e end
	e = englisch(t)
	if zahl > 1500 then merk, zahl = {}, 0; table.clear(M.fehlt) end
	merk[t] = e
	zahl += 1
	return e
end

-- Deutsch nur, wer Roblox auf Deutsch hat. Alle anderen sehen Englisch.
function M.deutsch(spieler)
	local s = game:GetService("RunService"):IsStudio() and spieler:GetAttribute("TestSprache") or spieler.LocaleId
	return string.lower(string.sub(s, 1, 2)) == "de"
end
function M.fuer(spieler, t) return if M.deutsch(spieler) then t else M.englisch(t) end
function M.T(t) return M.fuer(game:GetService("Players").LocalPlayer, t) end -- nur Client

return M
