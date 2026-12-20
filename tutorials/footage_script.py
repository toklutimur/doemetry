# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Narration for the nine tutorial videos (English, written from the scenario text in ``README.md``).

``NARRATION[<key>][<phase>]`` is a list of sentences; each sentence is one cached TTS request and is spoken
while the matching on-screen step runs (``record_footage.PHASES`` fixes the order). The data is synthetic and
the text says so once, early. No commercial package, brand, company or person is named
(``tests/test_record_footage.py`` runs the repo's forbidden-names guard over this text).
"""

from __future__ import annotations

PHASES = ("intro", "objective", "responses", "factors", "design", "data", "fit", "optimum", "outro")

NARRATION: dict[str, dict[str, list[str]]] = {
    "tablet": {
        "intro": [
            "Welcome to Doemetry. In this first tutorial we ask a simple kitchen-table question: under which conditions does an effervescent tablet dissolve fastest?",
            "A quick note: all numbers in this video are synthetic. They were generated for the tutorial, they are not real measurements.",
        ],
        "objective": [
            "We start a new design. Because we only want to understand a few factors and their interaction, we choose system characterization as the goal.",
        ],
        "responses": [
            "The response is the dissolve time in seconds, measured with a stopwatch until the last fizz is gone. We want it as small as possible, so the goal is minimize, with a target of thirty seconds and an upper limit of one hundred and twenty.",
        ],
        "factors": [
            "Now the factors. Water temperature runs from ten to fifty degrees, and water volume from one hundred to three hundred milliliters.",
            "Stirring is a categorical factor with two levels, no and yes.",
        ],
        "design": [
            "The wizard compares candidate designs. We take the full factorial: all eight corner combinations, plus three centre points that show how repeatable the measurement is.",
            "That makes eleven runs in random order. We finish the wizard and the worksheet opens.",
        ],
        "data": [
            "Now we enter the results of each run into the worksheet, one dissolve time per row.",
        ],
        "fit": [
            "On the analysis page we fit the model. Doemetry keeps only the terms that matter.",
            "Temperature, volume, stirring and the interaction of temperature with stirring remain. R squared is about zero point nine nine six, so the model explains the data very well.",
        ],
        "optimum": [
            "On the optimization page we ask for the best settings.",
            "The optimum is fifty degrees, three hundred milliliters, with stirring: the tablet dissolves in about forty-two seconds.",
        ],
        "outro": [
            "In a real experiment you would now run a confirmation test at these settings. That is the whole loop: question, design, data, model, optimum.",
        ],
    },
    "helicopter_screening": {
        "intro": [
            "In this tutorial we screen the factors of a paper helicopter: which design features really change the flight time?",
            "All numbers shown are synthetic, generated for the tutorial.",
        ],
        "objective": [
            "The first goal is screening, so we pick the screening objective in the wizard.",
        ],
        "responses": [
            "The response is the flight time in seconds. Longer is better, so we maximize it, from a minimum of one and a half seconds to a target of three.",
        ],
        "factors": [
            "There are five factors: wing length, body length and body width, plus two categorical ones, the paper weight and a paper clip.",
        ],
        "design": [
            "Five factors with all combinations would need thirty-two helicopters. A half fraction needs only sixteen and still separates all main effects.",
            "We choose the fractional factorial and use the linear model, because an interaction model would have as many unknowns as runs.",
        ],
        "data": [
            "We enter the sixteen flight times into the worksheet.",
        ],
        "fit": [
            "We fit the model. Doemetry thins it automatically: wing length, body length, paper and clip stay, and body width is dropped.",
            "R squared is about zero point nine seven six.",
        ],
        "optimum": [
            "The optimization page points the same way: the longest wings, the shortest body, the lighter paper and no clip give the longest flight, about three seconds. The next tutorial refines this with a response surface.",
        ],
        "outro": [
            "Screening told us which factors matter, with only sixteen runs.",
        ],
    },
    "helicopter_ccd": {
        "intro": [
            "This tutorial continues the helicopter story. Screening said longer wings are better, but wings that are too long flutter. So where is the sweet spot?",
            "The data is synthetic, made for this tutorial.",
        ],
        "objective": [
            "To find an optimum we need curvature, so we choose optimization, also called response surface methodology.",
        ],
        "responses": [
            "The response is again the flight time. We maximize it, from two and a half seconds up to a target of three point two.",
        ],
        "factors": [
            "Only the two important factors remain: wing length from eight to twelve centimeters and body length from four to eight.",
        ],
        "design": [
            "With two factors the wizard recommends the face-centred design. We pick the circumscribed central composite design from the alternative group instead, and use four centre points.",
            "Its axial points are rotatable, which gives twelve helicopters.",
        ],
        "data": [
            "We type the twelve measured flight times into the worksheet.",
        ],
        "fit": [
            "The quadratic model fits with an R squared of about zero point nine eight nine. The square terms capture the curvature we expected.",
        ],
        "optimum": [
            "The optimum is a wing of about eleven point two centimeters and a body of five point four, for a flight time of about two point nine six seconds.",
            "The contour plot shows the ridge around this point.",
        ],
        "outro": [
            "The next step would be a confirmation flight at exactly these dimensions.",
        ],
    },
    "catapult": {
        "intro": [
            "Today we want to hit a target: land a ball exactly two hundred and fifty centimeters away with a catapult, and make the shots repeatable.",
            "The data in this video is synthetic.",
        ],
        "objective": [
            "We choose optimization, because we need a model that predicts the distance.",
        ],
        "responses": [
            "The response is the distance in centimeters. This time the goal is not maximize or minimize but target: two hundred and fifty, with a tolerance from two hundred thirty-five to two hundred sixty-five.",
        ],
        "factors": [
            "The factors are the pull-back angle from one hundred to one hundred sixty degrees, the band hole and the pin position, both from one to four.",
        ],
        "design": [
            "We use the face-centred central composite design. It has only three levels per factor, so hole and pin stay whole numbers.",
            "With three centre points that is seventeen shots.",
        ],
        "data": [
            "We enter the seventeen measured distances.",
        ],
        "fit": [
            "The quadratic model reaches an R squared of about zero point nine nine seven.",
        ],
        "optimum": [
            "In the optimizer we also tell Doemetry that we can only set the angle by hand to within about three degrees. This switches on the Monte Carlo analysis.",
            "The optimum is about one hundred thirty-seven degrees, hole two point seven, pin two point four, giving two hundred and fifty centimeters. The Monte Carlo result says that, with the angle set to within three degrees, the chance of missing the target is only about two and a half percent.",
        ],
        "outro": [
            "Round the hole and pin to whole numbers, let the app predict that point, then fire a confirmation shot.",
        ],
    },
    "popcorn": {
        "intro": [
            "Microwave popcorn: we want the fewest unpopped kernels and the least burning. Those two goals pull in opposite directions.",
            "The numbers are synthetic, generated for the tutorial.",
        ],
        "objective": [
            "We choose optimization, because we have two responses to balance.",
        ],
        "responses": [
            "The first response is the percentage of popped kernels, which we maximize. The second is a burnt score from zero to ten, which we minimize.",
        ],
        "factors": [
            "The factors are the time from one hundred twenty to two hundred forty seconds, the power from sixty to one hundred percent, and the oil from zero to fifteen milliliters.",
        ],
        "design": [
            "The Box-Behnken design needs no extreme corner runs, which suits a microwave. With three centre points it is fifteen batches.",
        ],
        "data": [
            "We enter both responses for every batch.",
        ],
        "fit": [
            "Doemetry fits one model for each response. R squared is about zero point nine nine three for popped kernels and zero point nine nine eight for the burnt score.",
        ],
        "optimum": [
            "The optimizer combines both goals with desirability. The compromise is about one hundred seventy-seven seconds at seventy-eight percent power with fifteen milliliters of oil.",
            "That gives about eighty-seven percent popped and a burnt score of about one point nine five.",
        ],
        "outro": [
            "More time pops more kernels but burns more: desirability finds the best compromise.",
        ],
    },
    "cookies": {
        "intro": [
            "This is the advanced tutorial: cookies with a categorical factor and a constraint on the experimental region.",
            "All data is synthetic.",
        ],
        "objective": [
            "We choose optimization.",
        ],
        "responses": [
            "Two responses: the cookie diameter, with a target of eight centimeters, and the taste score, which we maximize.",
        ],
        "factors": [
            "The fat has three levels: butter, margarine and coconut oil. Then sugar, oven temperature and bake time.",
            "Too hot and too long burns the cookies, so we add a constraint: zero point one times the oven temperature plus the bake time must not exceed thirty-two.",
        ],
        "design": [
            "That constraint rules out classic designs, so we use a D-optimal design. A full quadratic model with a three-level factor has eighteen parameters, so we ask for twenty-six runs and no centre points.",
        ],
        "data": [
            "We enter the diameter and taste of all twenty-six trays.",
        ],
        "fit": [
            "Both models fit well: R squared about zero point nine six four for diameter and zero point nine eight for taste.",
        ],
        "optimum": [
            "The optimizer respects the constraint. The best cookie uses butter, about one hundred twenty-eight grams of sugar, one hundred seventy-six degrees and twelve minutes.",
            "Diameter is eight centimeters and taste is eight.",
        ],
        "outro": [
            "A constrained, mixed design handled in one wizard.",
        ],
    },
    "cress": {
        "intro": [
            "Which of seven candidate factors really affects the germination of cress? We screen them all in just twelve dishes.",
            "The data is synthetic, generated for this tutorial.",
        ],
        "objective": [
            "The objective is screening.",
        ],
        "responses": [
            "The response is the germination percentage after seventy-two hours. More is better.",
        ],
        "factors": [
            "Seven factors: water per day, light, temperature, surface, pre-soak time, seed count and cover. Four of them are categorical.",
        ],
        "design": [
            "The wizard recommends a sixteen-run fractional factorial, but a Plackett-Burman design needs only twelve. We pick it from the alternative group, with no centre points.",
            "Seven factors plus the constant make eight unknowns, so this design is saturated: there is no spare run to estimate noise.",
        ],
        "data": [
            "We enter the twelve germination percentages.",
        ],
        "fit": [
            "After fitting, Doemetry keeps four active factors: water, temperature, soak and cover. The other three are dropped. R squared is about zero point nine nine.",
        ],
        "optimum": [
            "The optimizer shows the settings for the highest germination using only the factors that matter.",
        ],
        "outro": [
            "Twelve dishes were enough to screen seven factors.",
        ],
    },
    "turning": {
        "intro": [
            "An industrial example: surface roughness in turning. A good finish usually means slow cutting, but we also want productivity.",
            "The data here is entirely synthetic.",
        ],
        "objective": [
            "We choose optimization.",
        ],
        "responses": [
            "The first response is the roughness, Ra, which we minimize. The second is the metal removal rate, which is not measured at all: it is a formula, cutting speed times feed times depth of cut. We type the formula right here, and we maximize it.",
        ],
        "factors": [
            "The factors are the cutting speed from one hundred to three hundred meters per minute, the feed from zero point zero five to zero point two five, and the depth of cut from half a millimeter to one and a half.",
        ],
        "design": [
            "A Box-Behnken design with three centre points gives fifteen runs.",
        ],
        "data": [
            "The worksheet already computes the removal rate from the formula, so we only enter the roughness values.",
        ],
        "fit": [
            "The roughness model has an R squared of about zero point nine nine nine. The removal rate needs no model: it is exact.",
        ],
        "optimum": [
            "The optimum is a cutting speed of three hundred, a feed of about zero point zero nine four and a depth of one and a half millimeters.",
            "The roughness is about zero point seven five, and the removal rate is evaluated from the formula: about forty-two point five.",
        ],
        "outro": [
            "Because the removal rate depends on the factors only, the optimizer evaluates the formula exactly instead of using a fitted model.",
        ],
    },
    # The cake is the general-audience video: the motion-graphics explainer (``EXPLAINER``) comes first and says
    # "synthetic" once, in its hook; these phases are the app part that follows it.
    "cake": {
        "intro": [
            "Now let's do it for real in Doemetry, starting from a blank project. We open the design wizard.",
        ],
        "objective": [
            "We want the best settings, so the goal is optimization.",
        ],
        "responses": [
            "First the two things we measure. Taste is a panel score from one to ten, and height is in centimeters. We want both as high as possible.",
        ],
        "factors": [
            "Then the four knobs: sugar from one hundred to two hundred grams, butter from sixty to one hundred forty grams, oven temperature from one hundred sixty to two hundred degrees, and bake time from twenty-five to forty-five minutes.",
        ],
        "design": [
            "The wizard offers designs that can see curves and interactions. We pick the face-centred central composite design, with the middle recipe baked three times.",
            "That is twenty-seven bakes, in random order.",
        ],
        "data": [
            "After baking, we type each cake's taste score and height into the worksheet.",
            "Each row is one cake, baked in the random order the design gave us, so a slowly warming kitchen or a tired taster cannot pass for an effect.",
            "Some cakes come out flat or dry, others tall and tender. Those differences are exactly what the model will learn from.",
            "Three of the rows are the same middle recipe. How much those three cakes differ tells us how noisy our tasting is.",
            "And if a cake had failed for a silly reason, like a dropped tray, we would simply leave that row out.",
        ],
        "fit": [
            "We fit the model. Doemetry keeps only the terms that matter, including the two pairs that work together: sugar with oven temperature, and oven temperature with bake time.",
            "R squared is about zero point nine nine for taste and zero point nine eight for height.",
        ],
        "optimum": [
            "Finally, we ask for the recipe that balances both goals. Doemetry searches the whole region, not just the twenty-seven recipes we baked.",
            "About one hundred forty-one grams of sugar, ninety-three grams of butter, one hundred eighty-eight degrees, and thirty-six minutes in the oven.",
        ],
        "outro": [
            "Let's write that down.",
        ],
    },
}

# The scenario whose video opens with the motion-graphics explainer (``record_footage.record_explained``).
EXPLAINER_KEY = "cake"

# The motion-graphics scenes of the cake video (``tutorials/motion_graphics.py``), in playing order. "app" marks
# where the recorded app part (``NARRATION["cake"]``) goes; every other key is one rendered scene.
EXPLAINER_ORDER = ("hook", "ofat", "factors", "design", "model", "app", "card")

EXPLAINER: dict[str, list[str]] = {
    "hook": [
        "Here is a simple question with a surprisingly tricky answer: what is the best recipe for a cake?",
        "Every number in this video is synthetic, made up for the tutorial, but the method is real.",
    ],
    "ofat": [
        "Most of us test one thing at a time. We start from our usual recipe, with a cool oven, and change only the sugar. More sugar tastes better, so we keep the sweetest cake.",
        "Then, with that sugar fixed, we change only the oven temperature, and pick the best one.",
        "It feels thorough. But now lift the fog. Sugar and heat work together: sugar browns faster in a hot oven. The tastiest cake, with less sugar and a hotter oven, was never even tried.",
    ],
    "factors": [
        "So let's be systematic. There are four knobs we can turn: sugar, butter, oven temperature and bake time, each with a sensible range for a home kitchen.",
        "And there are two things we judge: how good it tastes, scored by a tasting panel from one to ten, and how high it rises, measured with a ruler.",
    ],
    "design": [
        "Testing every combination would take hundreds of bakes. A designed experiment picks a smart set instead: the corners of the ranges, the middle of each side, and the middle recipe a few times.",
        "That is just twenty-seven cakes.",
    ],
    "model": [
        "From those twenty-seven results, a model learns how taste and height respond to every knob, curves and interactions included.",
        "The fog is gone. We can see the whole map, and the best balance of both goals is marked.",
        "Because we also want a tall cake, it sits a little away from the tastiest spot: a touch less taste, a bit more height, and still tastier than one at a time.",
    ],
    "card": [
        "So here is our recipe card: the best balance of taste and height, with a predicted taste of about seven point seven and a height of about six point one centimeters.",
        "Bake it once more to confirm it, and enjoy.",
    ],
}
