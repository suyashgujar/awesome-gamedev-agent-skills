class_name Data
## Names, descriptions and story text.

const ITEMS := {
	"room3_key": ["Key to Room 3", "key_tag"], "room2_key": ["Key to Room 2", "key_tag"], "room4_key": ["Key to Room 4", "key_tag"],
	"cellar_key": ["Cellar key", "key_iron"], "office_key": ["Office key", "key_brass"], "attic_key": ["Attic key", "key_small"],
	"back_key": ["Back door key", "key_iron"], "front_key": ["Front door key", "key_brass"], "cell_key": ["Rusted key", "key_iron"],
	"cabinet_key": ["Tiny key", "key_small"], "car_key": ["Car key", "key_small"],
	"minute_hand": ["Clock hand", "minute_hand"], "crank": ["Little crank", "crank"],
	"fuse_a": ["Ceramic fuse", "fuse"], "fuse_b": ["Ceramic fuse", "fuse"], "fuse_c": ["Ceramic fuse", "fuse"],
	"sedative": ["Sleeping drops", "sedative"],
	"card_edith": ["Place card: Edith", "place_card"], "card_clara": ["Place card: Clara", "place_card"], "card_thomas": ["Place card: Thomas", "place_card"],
	"winch_handle": ["Winch handle", "winch_handle"], "valve_wheel": ["Valve wheel", "valve_wheel"], "battery": ["Car battery", "battery"],
	"petrol": ["Petrol can", "metal_jerrycan"], "bolt_cutters": ["Bolt cutters", "bolt_cutters_01"], "crowbar": ["Crowbar", "crowbar_01"],
	"bottle": ["Empty bottle", "glass_bottle"], "bottle_2": ["Empty bottle", "glass_bottle"], "bottle_3": ["Empty bottle", "glass_bottle"],
}
const HAND := "hand"      # font styles used by the note screen
const TYPED := "typed"
const PRINT := "print"

const NOTES := {
	"newspaper": ["Old newspaper", PRINT, "THE HARROWMERE COURIER, 11 February 1991\n\nTRAGEDY AT GUEST HOUSE\n\nMrs Edith Pell and her two children, Clara and Thomas, were found on Sunday at Pell House, Fell Road. Fumes from a faulty boiler had filled the upper floor while they slept.\n\nThe hall clock was found stopped at {clock}. Neighbours say Mr Ambrose Pell has not allowed it to be wound since.\n\nMr Pell, who was away on business, had been told twice that the boiler needed repair."],
	"house_rules": ["House rules", TYPED, "WELCOME TO PELL HOUSE\n\nDinner is at seven.\nDoors are locked at ten, for everyone's comfort.\n\nWe do not run in the house.\nWe do not play the piano after dark.\nWe do not go down to the cellar.\n\nIf you cannot sleep, stay in bed.\nI will know.\n\nA. Pell"],
	"room1_note": ["Letter under the ornament", HAND, "He calls me Clara. I have told him my name is Maeve and he says yes, dear, and sets the table.\n\nHe hums when he walks. When you can hear him you are all right. When it stops, he is listening.\n\nHe looks first in the place you hid last time.\n\nThe music box belonged to the girl. He keeps the crank somewhere else so nobody can play it. It is the same tune as the piano.\n\nMaeve D., March 2009"],
	"scratches": ["Marks on the wall", HAND, "Tally marks, low down, at a child's height.\n\nYour hand knows them before you do. You made these.\n\nUnder the last row someone has scratched an arrow. It points at the floorboards by the window."],
	"ruth_wall": ["Page pinned to the wall", HAND, "14 August 1998\n\nHe has taken our keys to keep them safe. He laid a place at dinner for Sam with another boy's name on it.\n\nI have hidden the big suitcase in the attic with everything I know in it.\n\nThe kitchen window opens far enough for a child.\n\nR."],
	"ruth_letter": ["Letter in the suitcase", HAND, "To whoever opens this.\n\nTonight I will put Sam out of the kitchen window and tell them to run to the road and not turn round, not even if I call.\n\nThen I will go back upstairs and sing, so he thinks there are still two of us.\n\nHe is not cruel. He wants us to stay, and that is worse. He killed them by putting off a repair and he has been filling their chairs ever since.\n\nIf you are Sam: you ran. Good. You were always meant to.\n\nMum"],
	"nursery_note": ["Page from a diary", HAND, "CLARA PELL AGE {clara_word}. PRIVATE.\n\nDaddy says places at supper are always the same or it is not a family.\n\nDaddy has his back to the sideboard.\nMummy is opposite Daddy.\nI am on the window side.\nThomas is on the side by the hall because he runs off."],
	"ledger": ["Guest ledger", TYPED, "1998  R. HARROW AND CHILD. Child lost on the road. Thomas's chair empty.\n\n2009  M. DUNNE. For Clara. Would not settle.\n\n2016  T. BRANDT. For Edith. Would not settle.\n\n2025  I. CALDER. For Clara. In the cellar until she is calm.\n\nWrote to S. HARROW as a solicitor, about the mother's estate. Told them to come by Fell Road. Moved the road sign.\n\nThomas is coming home."],
	"ines_note": ["Postcard, never sent", HAND, "He thinks I am writing home.\n\nShed at the bottom of the yard. He turns his back when he does the lock but he says the numbers under his breath, like a prayer.\n\n{shed}\n\nThere are bolt cutters in there. The chain on the front door would last ten seconds.\n\nInes"],
	"ines_cell": ["Scratched into the plaster", HAND, "INES CALDER\nROOM 4\n\nI AM NOT CLARA\nI AM NOT CLARA\nI AM NOT CLARA"],
	"boiler_note": ["Card by the boiler", TYPED, "TO SHUT OFF STEAM TO THE LOW PASSAGE\n\nOne wheel is missing. Fit it first.\n\nEach wheel moves its own needle and the next one along. The third moves the first.\n\nAll three needles on green, together."],
	"belongings": ["List of belongings", TYPED, "M. DUNNE, one case, brown\nT. BRANDT, one case, green\nP. OKAFOR, one case, one umbrella\nL. AND J. WREN, two cases\nR. HARROW, one case, NOT FOUND\nI. CALDER, one rucksack\n\nThere are more pages. You stop reading."],
	"car_note": ["Note on the shelf", TYPED, "Car laid up for winter.\n\nBattery lifted out, kept dry in the cellar.\nTank empty. Can is in the shed.\nGarage door runs off the fuse board.\nThe key stays on me."],
	"graves": ["Three stones", PRINT, "EDITH     CLARA     THOMAS\n\nThe third stone has been cleaned. Under the name, newly cut, is a second date with the year left blank."],
	"portrait": ["The Pells", PRINT, "Ambrose, Edith, Clara and Thomas.\n\nSomeone has scratched out the boy's face, then scratched it out again, and again."],
	"slides": ["Family film", PRINT, "Three birthday cakes, three faces lit by candles.\n\nEDITH, {edith} candles.\nCLARA, {clara} candles.\nTHOMAS, {thomas} candles.\n\nThe film ends there. The rest of the reel is blank."],
	"guestbook": ["Guest book, August 1998", HAND, "12.8.98     The Wrens            Room 1\n\n14.8.98     Ruth Harrow          Room 2\n                    and Sam, aged 7\n\nYour name. Your mother's handwriting.\n\nThere is a column for the date each guest left. In that column, all the way down the page, there is nothing."],
}
const EMPTY_FINDS := ["Nothing but dust.", "Old napkins, folded.", "Buttons. Dozens of them, sorted by colour.", "A child's sock.", "Empty.", "Sheet music, all the same song.", "Reading glasses. Six pairs.", "Moth balls."]
const HOURS := ["twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"]
const MINUTES := {5: "five past", 10: "ten past", 15: "a quarter past", 20: "twenty past", 25: "twenty-five past", 30: "half past", 35: "twenty-five to", 40: "twenty to", 45: "a quarter to", 50: "ten to", 55: "five to"}
const NUMBERS := ["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN"]

static func clock_words(c: Array) -> String:
	var h: int = c[0]
	if c[1] > 30:
		h = (h + 1) % 12
	return "%s %s" % [MINUTES[int(c[1])], HOURS[h % 12]]

static func note_text(id: String, codes: Dictionary) -> String:
	var t: String = NOTES[id][2]
	return t.format({"clock": clock_words(codes.clock), "shed": "  ".join(codes.shed.map(func(d: int) -> String: return str(int(d)))),
		"edith": str(int(codes.ages[0])), "clara": str(int(codes.ages[1])), "thomas": str(int(codes.ages[2])), "clara_word": NUMBERS[int(codes.ages[1])]})

const NIGHT_LINES := [
	"", "NIGHT ONE\n\nThe door is locked from the outside.",
	"NIGHT TWO\n\nHe has put your shoes by the bed.\nSomewhere in the house, thin wires with little bells.",
	"NIGHT THREE\n\nHammering, before dawn.\nSome of the ways through are nailed shut.",
	"NIGHT FOUR\n\nHe has stopped wishing you goodnight.\nThe upstairs lamps are out.",
	"NIGHT FIVE\n\nTomorrow he will lay your place at the table.\nHe is not humming any more.",
]
const CATCH_LINES := ["There you are, Thomas.", "Up again? You will be tired in the morning.", "Your mother is worried sick.", "I have asked you not to run.", "Bed, now. There's a good boy."]
const SPOT_LINES := ["Thomas!", "I can see you, Thomas.", "Come away from there.", "We do not run in this house!"]
const LOST_LINES := ["Thomas? Supper is getting cold.", "You always liked hiding.", "I only want to talk.", "Where have you got to?"]
const HEAR_LINES := ["Who is that?", "Thomas? Is that you?", "Mind the furniture, please."]

const ENDINGS := {
	"front": ["THE ROAD", "You run the way you ran when you were seven.\n\nThis time nobody is singing behind you.\n\nWhen the police reach Pell House the table is laid for four and the kettle is still warm. In the cellar they find a young woman called Ines Calder, alive. She asks why you did not come down."],
	"car": ["FELL ROAD", "The old car takes the gate with it.\n\nIn the mirror he stands on the gravel in his cardigan, one hand up, like any father seeing off his child.\n\nThey find Ines Calder in the cellar two days later. She had heard the engine. She had thought you were coming back."],
	"together": ["CHECKED OUT", "Ines does not let go of your hand until the first houses.\n\nIn the morning you go back with six officers, and in the column where the guests should have signed out, you write the date. Then your name. Then hers.\n\nThen, in your best handwriting, your mother's."],
	"caught": ["FAMILY SUPPER", "Edith is quiet tonight. Clara will not eat.\n\nHe fills your glass and turns the little card so it faces you.\n\nTHOMAS.\n\n\"There,\" says your father. \"Isn't this nice.\""],
}

## Short reminders for the journal: [show when, done when, text].
const LEADS := [
	["", "room3_open", "Get out of Room 3. The marks on the wall mean something."],
	["room3_open", "clock_done", "The hall clock never runs. It has lost a hand, and it stopped at a certain time."],
	["room3_open", "frontdoor_open", "Front door: a lock, a chain and nailed boards."],
	["room3_open", "melody_known", "The music box in Room 1 needs its crank."],
	["melody_known", "piano_done", "Play the music box tune on the parlour piano. It will be loud."],
	["cellar_open", "power", "The fuse board in the cellar needs three fuses and the right switches."],
	["power", "nursery_seen", "The dumbwaiter in the kitchen has power now."],
	["attic_open", "ruth_done", "Search the attic. Someone hid a suitcase there."],
	["attic_open", "slides_seen", "The projector in the attic needs power."],
	["nursery_seen", "seating_done", "Three place cards belong on the dining table. Clara wrote down who sits where."],
	["office_open", "safe_done", "The office safe: three numbers, oldest first."],
	["yard_open", "shed_open", "The shed has a four-digit lock. Someone in Room 4 knew the number."],
	["cellar_open", "steam_off", "Steam blocks the low passage in the cellar. The boiler can shut it off."],
	["yard_open", "well_done", "The well has a rope but no winch handle."],
	["steam_off", "ines_free", "Someone is behind the iron door in the cellar."],
	["read_car_note", "car_ready", "His car needs a battery, petrol, power for the garage door, and the key he carries."],
	["read_car_note", "car_key_taken", "He takes tea in the parlour. The bathroom cabinet has sleeping drops."],
]
