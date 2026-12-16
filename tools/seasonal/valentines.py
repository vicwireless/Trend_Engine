"""Valentine's Day 2027 printables: content, pages, listing copy, images, pins, QA and the release manifest.

    python -m tools.seasonal.valentines build   --work <dir>     # PDFs, listing images, pins, print QA
    python -m tools.seasonal.valentines manifest                # releases/2026-12-16-valentines.yaml (new DRAFT listings)

Unlike the November release these are NEW listings, created as drafts in the right Etsy category
(Party Games 1350, Templates 1874). The owner ticks the AI field and publishes each one; nothing is
replaced in place. Original text and code-drawn icons only (CLAUDE.md rule 3;
data/ip/2026-12-16-valentines-ip-screen.yaml).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import html
import json
import random
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageCms

from src.executor.hashing import file_sha256, payload_sha256
from src.qa.print_qa import PrintSpec, TextLayer, run

from . import listing as L
from . import pages as P
from .build import ROOT, SIZES, document, merge, render
from .catalog import DISCLOSURE
from .icons import VALENTINE_BINGO, icon

e = html.escape
OUT = "assets/digital/2026-12-16-valentines"
PINS = "assets/pins/2026-12-16"
NICHE = "valentines-printables"
COST_SNAPSHOT = "data/costs/2026-12-16-products.json"
TAX_PARTY_GAMES, TAX_TEMPLATES = 1350, 1874   # read from live Etsy listings on 2026-12-16
PAL = "valentine"

# ---------------------------------------------------------------- content
CARD_LINES = [
    ("heart", "You have a big heart, Valentine!"), ("love letter", "You've got mail, and a friend!"),
    ("cupcake", "You're the sweetest, Valentine!"), ("lollipop", "I'm a sucker for a friend like you!"),
    ("chocolates", "Class is sweeter with you in it!"), ("bee", "You're the bee's knees!"),
    ("bird", "Tweet, tweet, you're so sweet!"), ("key", "You hold the key to a great day!"),
    ("butterfly", "You make my heart flutter!"), ("strawberry", "You're berry special!"),
    ("cherries", "We make a great pair!"), ("ice cream", "You're so cool, Valentine!"),
    ("crown", "You rule, Valentine!"), ("rainbow", "You color my world!"),
    ("flower", "Our friendship keeps growing!"), ("sun", "You brighten my day!"),
    ("kite", "You make my spirits soar!"), ("balloon", "You lift me up, Valentine!"),
    ("bow", "You're a gift, Valentine!"), ("star", "You're a star, Valentine!"),
    ("cookie", "You're one smart cookie!"), ("cocoa", "You warm my heart!"),
    ("moon", "You're out of this world!"), ("apple", "You're the apple of my eye!"),
]
COUPONS = [
    "Breakfast in bed", "Dinner of your choice, cooked by me", "One movie night, you pick", "A long back rub",
    "A day with no chores", "Coffee run, my treat", "A slow morning with no alarms", "One dessert date",
    "A picnic for two", "A walk at sunset", "One hour of my full attention", "You win this argument",
    "The remote is yours for a night", "A packed lunch with a note inside", "One car wash, done by me",
    "A weekend adventure, your plan", "A foot rub", "I do the dishes for a week", "A handwritten love letter",
    "One dance in the kitchen", "A night of stargazing", "Game night, your game", "A bubble bath, run by me",
    "Sleep in, I've got the morning", "One yes to anything reasonable", "Your favorite snack, delivered",
    "A day trip, I drive", "A phone-free dinner", "Cook together night", "A playlist made just for you",
    "Laundry folded for a week", "A photo walk together", "Your favorite takeout", "One surprise date",
    "A hug on demand, forever", "Wild card: you name it",
]
DATE_QUESTIONS = [
    "What is your favorite memory of us from this year?", "When did you first know you liked me?",
    "What is a small thing I do that makes your day better?", "What is a trip you'd love for us to take?",
    "What song makes you think of us?", "What is something new you'd like us to try together?",
    "What was your first impression of me?", "What is your idea of a perfect lazy Sunday?",
    "What is the best meal we've ever shared?", "What is something you admire about me?",
    "What is a tradition you'd like us to start?", "Which of our photos is your favorite, and why?",
    "What makes you feel most loved?", "What is a dream you haven't told me about yet?",
    "What is the funniest thing that has happened to us?", "What is one thing you'd like more of in our week?",
    "What did you want to be when you were little?", "Where do you see us in five years?",
    "What is a skill you'd like to learn together?", "What is your favorite way to spend an evening in?",
    "What is the kindest thing someone has done for you?", "What is a place that feels like home to you?",
    "What is something I've taught you?", "What is something you've taught me?",
    "What is a moment you were really proud of me?", "What would our perfect day off look like?",
    "What is a food you could eat forever?", "What is one thing on your wish list for this year?",
    "What is a habit of mine you find secretly charming?", "What is a book, show or film you want us to share?",
    "What makes you laugh the hardest?", "What is a challenge we handled well together?",
    "How do you most like to be cheered up?", "What is your favorite thing about our home?",
    "What is a compliment you've never forgotten?", "What is one adventure still on your list?",
    "What is something you're looking forward to?", "What does a great evening out look like to you?",
    "What is a little luxury that always feels worth it?", "What is your favorite season with me, and why?",
    "What is something you'd like to celebrate more?", "What is a hobby you miss?",
    "What is the best gift you've ever been given?", "What is one thing I should know about your week?",
    "What is a memory from before we met that you'd share with me?", "What would you name our boat?",
    "What is one thing we should do before next Valentine's Day?", "What are three words you'd use for us?",
]
WORDS_EASY = ["LOVE", "HEART", "HUG", "KISS", "CARD", "ROSE", "PINK", "RED", "CANDY", "SWEET", "FRIEND", "CUPID"]
WORDS_HARD = ["VALENTINE", "FRIENDSHIP", "CHOCOLATE", "FEBRUARY", "FLOWERS", "SWEETHEART", "KINDNESS", "BALLOON",
              "ENVELOPE", "CUPCAKE", "ARROW", "HAPPY", "SMILE", "LETTER", "RIBBON", "BOUQUET", "SECRET", "FOREVER"]
SCRAMBLE = ["HEART", "CANDY", "ROSES", "FRIEND", "CUPID", "SWEET", "LETTER", "ARROW", "KISSES", "FLOWER", "RIBBON", "BALLOON"]
PICK_ONE = [("Chocolate", "Gummy candy"), ("Give a card", "Get a card"), ("Pink", "Red"), ("Hearts", "Stars"),
            ("Cupcake", "Cookie"), ("Party games", "Craft time"), ("Hugs", "High fives"), ("Roses", "Balloons"),
            ("Make a card", "Buy a card"), ("Sweet", "Sour")]
HUNT_CLUES = [
    ("I keep your milk and veggies cold. Open my door for the clue I hold.", "Refrigerator"),
    ("I have four legs but cannot walk. Around me families eat and talk.", "Dining table"),
    ("Soft and fluffy, I rest your head. Look for the next clue on your bed.", "Pillow"),
    ("I spin your clothes till they are clean. Peek inside this wash machine.", "Washing machine"),
    ("I hold the stories that you read. Between my books is what you need.", "Bookshelf"),
    ("Step on me to wipe your feet. By the door is where we meet.", "Doormat"),
    ("I show your face but I'm not you. Behind my glass you'll find a clue.", "Mirror"),
    ("Turn me on to light the room. Under my shade you'll find it soon.", "Lamp"),
    ("Brush, brush, brush, both day and night. Your clue is where your smile gets bright.", "Bathroom sink"),
    ("I keep your toes all warm and snug. Check the drawer and give a tug.", "Sock drawer"),
    ("Sit on me to watch a show. Under a cushion you should go.", "Couch"),
    ("Hearts and hugs and something sweet. Check the chair where you sit to eat!", "Your chair at the table (the prize)"),
]


# ---------------------------------------------------------------- pages
def classroom_cards():
    k, lab = "Classroom Valentines", "Printable Classroom Valentine Cards"

    def cards(items):
        out = ""
        for ic, line in items:
            out += (f'<div class="card" style="padding:6pt 12pt"><div class="ci" style="font-size:40pt">{icon(ic)}</div>'
                    f'<div class="txt small" style="color:var(--a)">{e(line)}</div>'
                    '<div class="field" style="width:88%;margin-top:8pt">To<span></span></div><div class="field" style="width:88%">From<span></span></div></div>')
        return f'<div class="cards">{out}</div>'

    pages = [P.cover("Printable kids valentines", "Classroom Valentine Cards", "48 cards, 24 designs, no candy needed",
                     ["heart", "love letter", "cupcake"],
                     ["Print on cardstock. You need 6 pages for a class of up to 48.", "Cut along the dashed lines: 8 cards per page.",
                      "Let your child write the To and From names.", "Hand them out as they are, or tape on a pencil, sticker or treat."],
                     ["48 valentine cards (24 designs, each twice)", "8 blank cards for your own message", "To and From lines on every card",
                      "Kind, friendly messages for the whole class", "Letter and A4 sizes"], lab)]
    order = CARD_LINES[:12] + CARD_LINES[:12] + CARD_LINES[12:] + CARD_LINES[12:]
    for part in P.chunks(order, 8):
        pages.append(P.page(P.head(k, "Valentine Cards") + '<div class="cutnote">Cut along the dashed lines.</div>' + cards(part), lab))
    blanks = "".join(f'<div class="card"><div class="ci" style="font-size:36pt">{icon(ic)}</div>{P.lines(2)}'
                     '<div class="field" style="width:88%;margin-top:6pt">To<span></span></div><div class="field" style="width:88%">From<span></span></div></div>'
                     for ic in ["heart", "star", "flower", "rainbow", "sun", "bow", "balloon", "butterfly"])
    pages.append(P.page(P.head(k, "Write Your Own") + '<div class="cutnote">Blank cards for your own message.</div>' + f'<div class="cards">{blanks}</div>', lab))
    return pages


def love_coupons():
    k, lab = "Love Coupons", "Printable Love Coupon Book"

    def sheet(items):
        return '<div class="coupons">' + "".join(
            f'<div class="coupon"><div class="k">This coupon is good for</div><div class="t">{e(t)}</div>'
            '<div class="f"><span>To</span><span>From</span></div></div>' for t in items) + "</div>"

    blank = '<div class="coupons">' + "".join(
        '<div class="coupon"><div class="k">This coupon is good for</div><div class="field" style="height:26pt">&nbsp;<span></span></div>'
        '<div class="f"><span>To</span><span>From</span></div></div>' for _ in range(12)) + "</div>"
    covers = '<div class="certs">' + "".join(
        f'<div class="cert"><div><div class="ci">{icon(a)}{icon(b)}</div><div class="ct">{e(t)}</div></div>'
        '<div class="cf"><div>For</div><div>With love from</div><div>Valid</div></div></div>'
        for t, a, b in [("Love Coupons", "heart", "love letter"), ("Just for You", "rose", "heart"), ("A Book of IOUs", "key", "lock")]) + "</div>"
    return [P.cover("Printable gift for him or her", "Love Coupons", "36 ready-made coupons plus blanks", ["heart", "love letter", "rose"],
                    ["Print the pages on cardstock.", "Cut the coupons apart along the dashed lines.",
                     "Pick a cover, stack the coupons you like and staple the left edge.", "Fill in the names and give your book."],
                    ["36 ready-made love coupons", "12 blank coupons to write your own", "3 booklet covers",
                     "Sweet, family-friendly wording", "Letter and A4 sizes"], lab),
            P.page(P.head(k, "Booklet Covers") + '<div class="cutnote">Cut out one cover and staple it on top.</div>' + covers, lab),
            *[P.page(P.head(k, "Love Coupons") + '<div class="cutnote">Cut apart and staple into a booklet.</div>' + sheet(part), lab)
              for part in P.chunks(COUPONS, 12)],
            P.page(P.head(k, "Blank Coupons") + '<div class="cutnote">Write your own.</div>' + blank, lab)]


def _bingo_cards(n, seed=214):
    rng = random.Random(seed)
    seen, out = set(), []
    while len(out) < n:
        pick = tuple(rng.sample(VALENTINE_BINGO, 24))
        if pick not in seen:
            seen.add(pick)
            out.append(list(pick))
    return out


def bingo():
    k, lab = "Valentine Bingo", "Valentine Bingo, 30 Cards"
    pages = [P.cover("Printable party game", "Valentine Bingo", "30 different picture cards", ["heart", "cupcake", "rose"],
                     ["Give every player a bingo card and some markers: candy hearts, buttons or coins.", "Cut out the calling cards and mix them in a bowl.",
                      "Draw a calling card and show the picture. Players cover it if they have it.", "First to cover five in a row shouts BINGO!"],
                     ["30 unique picture bingo cards (2 per page)", "30 calling cards", "No reading needed, ages 3 and up", "Letter and A4 sizes"], lab)]
    for pi, pair in enumerate(P.chunks(_bingo_cards(30), 2)):
        cards = ""
        for ci, card in enumerate(pair):
            cells = card[:12] + ["FREE"] + card[12:]
            grid = "".join('<div class="bcell free">FREE</div>' if c == "FREE" else f'<div class="bcell">{icon(c)}{e(c)}</div>' for c in cells)
            cards += ('<div class="bcard"><div class="bhead"><span>B</span><span>I</span><span>N</span><span>G</span><span>O</span></div>'
                      f'<div class="bgrid">{grid}</div><div class="bnum">Card {pi * 2 + ci + 1} of 30</div></div>')
        pages.append(P.page(f'<div class="kicker">{e(k)}</div><div class="bingo2" style="margin-top:4pt">{cards}</div>', lab))
    for part in P.chunks(VALENTINE_BINGO, 16):
        pages.append(P.page(P.head(k, "Calling Cards", "Cut apart, mix in a bowl and draw one at a time.")
                            + f'<div class="calls">{"".join(f"""<div class="call">{icon(c)}{e(c)}</div>""" for c in part)}</div>', lab))
    return pages


def word_games():
    k, lab = "Valentine Word Games", "Valentine Word Games for Kids"
    easy, eu = P.ws_solved(WORDS_EASY, 11, 214)
    hard, hu = P.ws_solved(WORDS_HARD, 15, 2027)
    scr = "".join(f'<div class="field"><b style="letter-spacing:0.25em;min-width:1.9in">{P.scramble(w, 70 + i)}</b><span></span></div>'
                  for i, w in enumerate(SCRAMBLE))
    az = "".join(f'<div class="field"><b style="color:var(--b);font-family:Fraunces;font-size:14pt;min-width:18pt">{ch}</b><span></span></div>'
                 for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return [P.cover("Printable kids activities", "Valentine Word Games", "Puzzles for the class party", ["heart", "love letter", "star"],
                    ["Print one set per child.", "Start with the easy word search, then try the big one.",
                     "Unscramble the words, circle your picks and fill in the A to Z page.", "Check your work with the answer keys."],
                    ["Easy word search (12 words)", "Big word search (18 words)", "Word scramble (12 words)", "Things I Love, A to Z",
                     "Pick One game", "Answer keys for all three puzzles", "Letter and A4 sizes"], lab),
            P.page(P.head(k, "Valentine Word Search", "Easy: words go across, down and diagonally.", ["heart", "flower", "star"])
                   + P.ws_html(easy, cell="0.5in", fs="18pt") + P.wordlist(WORDS_EASY), lab),
            P.page(P.head(k, "Big Valentine Word Search", "Find all 18 words.", ["love letter", "balloon", "cupcake"])
                   + P.ws_html(hard, cell="0.38in", fs="13.5pt") + P.wordlist(WORDS_HARD), lab),
            P.page(P.head(k, "Valentine Word Scramble", "Unscramble each Valentine word.", ["rose", "arrow heart", "bow"]) + f'<div class="form">{scr}</div>', lab),
            P.page(P.head(k, "Things I Love, A to Z", "Write something you love that starts with each letter.")
                   + f'<div class="form" style="grid-template-columns:1fr 1fr;column-gap:18pt">{az}</div>', lab),
            P.pairs_page(k, "Pick One!", "Circle the one you would pick in each row.", PICK_ONE, lab, ["cupcake", "cookie", "lollipop"]),
            P.page(P.head(k, "Answer Key: Easy Word Search") + P.ws_html(easy, eu, cell="0.5in", fs="18pt"), lab),
            P.page(P.head(k, "Answer Key: Big Word Search") + P.ws_html(hard, hu, cell="0.38in", fs="13.5pt"), lab),
            P.page(P.head(k, "Answer Key: Word Scramble") + '<div class="answers">'
                   + "".join(f"<p><b>{i}.</b> {P.scramble(w, 69 + i)} = {w}</p>" for i, w in enumerate(SCRAMBLE, 1)) + "</div>", lab)]


def date_cards():
    k, lab = "Couples Cards", "Couples Conversation Cards"
    return [P.cover("Printable couples game", "Couples Conversation Cards", "48 questions worth asking", ["heart", "cocoa", "candle"],
                    ["Print the cards on cardstock and cut them apart.", "Stack them face down on the table.",
                     "Take turns drawing a card. Both of you answer.", "No phones, no rush. Keep the deck for next time."],
                    ["48 conversation cards (8 per page)", "8 blank cards for your own questions", "Warm, light and family-friendly", "Letter and A4 sizes"], lab),
            *P.card_pages(k, "Conversation Cards", DATE_QUESTIONS, lab, lab="You both answer",
                          icons=["heart", "candle", "cocoa", "rose", "star", "moon"], small=True),
            *P.card_pages(k, "Write Your Own", [""] * 8, lab, lab="You both answer")]


def scavenger_hunt():
    k, lab = "Valentine Scavenger Hunt", "Valentine Scavenger Hunt for Kids"
    clues = [(f"Clue {i}", c, 0) for i, (c, _) in enumerate(HUNT_CLUES, 1)]
    return [P.cover("Printable kids game", "Valentine Scavenger Hunt", "12 rhyming clues around the house", ["key", "heart", "gift"],
                    ["Cut the clue cards apart and keep Clue 1 to hand to the kids.", "Hide each next clue in the spot the clue before it describes.",
                     "Use the hiding guide so nothing ends up in the wrong place.", "Hide a small Valentine treat at the finish."],
                    ["12 rhyming clue cards", "Hiding guide for grown-ups", "Works in any home, no prep beyond printing", "Letter and A4 sizes"], lab),
            P.page(P.head(k, "Hiding Guide", "For grown-ups only!", ["key", "lock", "key"]) + '<ol class="steps">'
                   + "".join(f"<li>{e(s)}</li>" for s in ["Cut the clue cards apart.", "Hand Clue 1 to the kids to start.",
                                                           "Hide each next clue where the one before it points.", "Put the prize at the last stop."])
                   + '</ol><div class="box"><h2>Where each clue leads</h2><div class="answers" style="columns:2">'
                   + "".join(f"<p><b>Clue {i}</b> leads to: {e(a)}</p>" for i, (_, a) in enumerate(HUNT_CLUES, 1)) + "</div></div>", lab),
            *P.card_pages(k, "Scavenger Hunt Clues", clues[:8], lab, small=True, icons=["heart", "key", "star", "love letter"]),
            *P.card_pages(k, "Scavenger Hunt Clues", clues[8:], lab, small=True, icons=["heart", "key", "star", "love letter"], per=4)]


def bundle_cover():
    return P.bundle_cover("Printable party pack", "Kids Valentine Party Bundle", "Cards, bingo, puzzles and a clue hunt",
                          ["heart", "cupcake", "balloon"],
                          ["Classroom Valentine Cards (48 cards plus blanks)", "Valentine Bingo (30 picture cards)",
                           "Valentine Word Games (2 word searches, scramble, answer keys)", "Valentine Scavenger Hunt (12 rhyming clues)"],
                          "Kids Valentine Party Bundle")


SINGLES = {"valentine-love-coupons": love_coupons, "valentine-classroom-cards": classroom_cards, "valentine-bingo": bingo,
           "valentine-word-games": word_games, "couples-conversation-cards": date_cards, "valentine-scavenger-hunt": scavenger_hunt}
BUNDLE = ("kids-valentine-party-bundle", ["valentine-classroom-cards", "valentine-bingo", "valentine-word-games", "valentine-scavenger-hunt"])

# ---------------------------------------------------------------- listing copy
CATALOG = {
    "valentine-love-coupons": dict(
        price=3.49, taxonomy_id=TAX_TEMPLATES, board="Valentine's Day Gifts",
        title="Love Coupons Printable, Coupon Book for Him or Her, Valentines Day Gift, Anniversary Gift",
        tags=["love coupons", "coupon book", "valentines gift him", "valentines gift her", "printable coupons", "anniversary gift",
              "gift for boyfriend", "gift for husband", "gift for wife", "last minute gift", "love coupon book", "romantic gift",
              "instant download"],
        hero="Love Coupons", sub="36 coupons, blanks and covers",
        intro="A gift that costs almost nothing and gets used all year: 36 ready-made love coupons, from breakfast in bed to a phone-free dinner, plus blanks to write your own and three booklet covers.",
        gets=["36 ready-made love coupons (12 per page)", "12 blank coupons to write your own", "3 booklet covers", "Family-friendly wording", "6 pages in each size"],
        show=[1, 3, 2], close=[3, 2]),
    "valentine-classroom-cards": dict(
        price=2.99, taxonomy_id=TAX_TEMPLATES, board="Valentine's Day for Kids",
        title="Classroom Valentine Cards Printable, Kids Valentines for School, 48 Cards, Non Candy Exchange",
        tags=["classroom valentines", "kids valentine cards", "printable valentines", "school valentines", "valentine exchange",
              "non candy valentine", "valentines for class", "preschool valentine", "valentine cards kids", "punny valentines",
              "daycare valentines", "valentines day cards", "instant download"],
        hero="Classroom Valentines", sub="48 cards, 24 designs",
        intro="Forty-eight friendly valentine cards for the class exchange, in 24 hand-drawn-style designs with kind, punny messages that suit every classmate. No candy needed.",
        gets=["48 valentine cards (24 designs, each twice)", "8 blank cards for your own message", "To and From lines on every card", "8 cards per page, easy straight cuts", "8 pages in each size"],
        show=[1, 2, 5], close=[2, 5]),
    "valentine-bingo": dict(
        price=2.49, taxonomy_id=TAX_PARTY_GAMES, board="Valentine's Day for Kids",
        title="Valentine Bingo Printable, 30 Picture Cards, Kids Classroom Party Game, Valentines Day Bingo",
        tags=["valentine bingo", "valentines day bingo", "classroom party game", "kids valentine game", "bingo cards print",
              "valentine party game", "picture bingo", "preschool valentine", "school party game", "30 bingo cards",
              "valentines printable", "valentine games kid", "instant download"],
        hero="Valentine Bingo", sub="30 different picture cards",
        intro="Thirty different picture bingo cards with sweet, hand-drawn-style icons. No reading needed, so it works for preschool, the class party and family night.",
        gets=["30 unique bingo cards (2 per page)", "30 picture calling cards", "How-to-play page", "18 pages in each size"],
        show=[1, 2, 17], close=[2, 3]),
    "valentine-word-games": dict(
        price=2.49, taxonomy_id=TAX_PARTY_GAMES, board="Valentine's Day for Kids",
        title="Valentine Word Search Printable, Kids Word Games, Word Scramble, Classroom Party Activity Sheets",
        tags=["word search kids", "kids valentine game", "word scramble", "classroom activity", "valentine puzzles",
              "kids activity sheets", "valentine worksheet", "valentines printable", "school party game", "valentine activity",
              "puzzles with answers", "valentine games kid", "instant download"],
        hero="Valentine Word Games", sub="2 word searches, scramble, answers",
        intro="Quiet Valentine's fun for the class party or a rainy afternoon: an easy word search, a big one, a word scramble, a Pick One game and an A to Z challenge, with answer keys.",
        gets=["Easy word search (12 words)", "Big word search (18 words)", "Word scramble (12 words)", "Things I Love, A to Z", "Pick One game (10 pairs)", "Answer keys for all three puzzles", "9 pages in each size"],
        show=[1, 2, 3], close=[3, 8]),
    "couples-conversation-cards": dict(
        price=2.99, taxonomy_id=TAX_PARTY_GAMES, board="Valentine's Day Gifts",
        title="Couples Conversation Cards Printable, Questions for Two, Valentines Day Gift, 48 Cards",
        tags=["couples cards", "couples questions", "conversation cards", "couples game", "valentines gift him", "valentines gift her",
              "questions for two", "anniversary gift", "couple questions", "romantic gift", "couples card game", "gift for couple",
              "instant download"],
        hero="Couples Conversation Cards", sub="48 questions for two",
        intro="Forty-eight warm, easy questions for a dinner out or a night in. Draw a card, both answer, and find out something new about the person you know best.",
        gets=["48 conversation cards (8 per page)", "8 blank cards for your own questions", "Light and family-friendly", "8 pages in each size"],
        show=[1, 2, 4], close=[2, 5]),
    "valentine-scavenger-hunt": dict(
        price=2.49, taxonomy_id=TAX_PARTY_GAMES, board="Valentine's Day for Kids",
        title="Valentine Scavenger Hunt Printable, Kids Treasure Hunt Clues, Indoor Valentines Day Game",
        tags=["valentine hunt", "scavenger hunt clues", "kids treasure hunt", "valentine game kids", "indoor treasure hunt",
              "valentines morning", "rhyming clues", "valentine surprise", "kids valentine gift", "family valentine",
              "valentines printable", "treasure hunt kids", "instant download"],
        hero="Valentine Scavenger Hunt", sub="12 rhyming clues, any home",
        intro="Turn a small Valentine treat into a morning adventure: twelve rhyming clues lead from the fridge to the bookshelf to the finish. Works in any home, and the hiding guide does the thinking for you.",
        gets=["12 rhyming clue cards", "Hiding guide for grown-ups", "How-to page", "4 pages in each size"],
        show=[1, 3, 2], close=[3, 2]),
    "kids-valentine-party-bundle": dict(
        price=6.99, taxonomy_id=TAX_PARTY_GAMES, board="Valentine's Day for Kids", bundle=True,
        title="Kids Valentine Party Bundle Printable, Classroom Cards, Bingo, Word Search, Scavenger Hunt",
        tags=["valentine bundle", "kids valentine party", "classroom valentines", "valentine bingo", "word search kids",
              "scavenger hunt clues", "valentine party game", "class party games", "valentines printable", "room parent ideas",
              "valentine games kid", "school valentines", "instant download"],
        hero="Kids Valentine Party Bundle", sub="Cards, bingo, puzzles, clue hunt",
        intro="Everything for the class party or a Valentine's afternoon at home in one download: the exchange cards, a bingo game for the whole room, quiet puzzles and a clue hunt.",
        gets=["Classroom Valentine Cards: 48 cards plus blanks", "Valentine Bingo: 30 picture cards and calling cards", "Valentine Word Games: 2 word searches, scramble, answer keys",
              "Valentine Scavenger Hunt: 12 rhyming clues", "40 pages in each size"],
        show=[1, 3, 11], close=[11, 29]),
}
for _k, _c in CATALOG.items():
    _c["palette"] = PAL


def description(c: dict) -> str:
    gets = "\n".join(f"• {g}" for g in c["gets"])
    return (f"{c['intro']}\n\n"
            f"WHAT YOU GET\n{gets}\n• 2 PDF files: US Letter (8.5 x 11 in) and A4\n\n"
            "HOW IT WORKS\n"
            "1. Buy and download the PDFs from your Etsy account (Purchases and reviews), or from the email Etsy sends you.\n"
            "2. Print at home, at the library or at a copy shop. Regular paper works; cardstock is nicer for cards.\n"
            "3. Cut where there are dashed lines. Print as many copies as your own class or family needs.\n\n"
            "PLEASE NOTE\n"
            "This is a digital download. Nothing will be shipped. Colors may vary slightly by printer. "
            "For personal, classroom and single-office use; please don't resell or share the files. "
            f"{DISCLOSURE}")


# ---------------------------------------------------------------- build
def build(work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    jobs = []

    def add(name, pages):
        for size, (w, h) in SIZES.items():
            hp = work / f"{name}-{size}.html"
            hp.write_text(document(pages, PAL, size), encoding="utf-8")
            jobs.append({"html": str(hp), "pdf": str(work / f"{name}-{size}.pdf"), "width": w, "height": h})

    for key, fn in SINGLES.items():
        add(key, fn())
    add(BUNDLE[0] + "-cover", [bundle_cover()])
    render(jobs, work)
    for key in list(SINGLES) + [BUNDLE[0]]:
        d = ROOT / OUT / key
        d.mkdir(parents=True, exist_ok=True)
        for size in SIZES:
            name = f"{key}-{'us-letter' if size == 'letter' else 'a4'}.pdf"
            parts = ([work / f"{key}-{size}.pdf"] if key in SINGLES else
                     [work / f"{key}-cover-{size}.pdf"] + [work / f"{m}-{size}.pdf" for m in BUNDLE[1]])
            n = merge(parts, d / name, key.replace("-", " ").title())
            print(key, size, n, "pages")
        prev = work / "prev" / key
        prev.mkdir(parents=True, exist_ok=True)
        for old in prev.glob("p-*.png"):
            old.unlink()
        subprocess.run(["pdftoppm", "-r", "140", "-png", str(d / f"{key}-us-letter.pdf"), str(prev / "p")], check=True)

    # listing images and pins
    jobs, pins = [], []
    (ROOT / PINS).mkdir(parents=True, exist_ok=True)
    for key, c in CATALOG.items():
        pv = L.previews(work, key)
        d = ROOT / OUT / key / "images"
        d.mkdir(parents=True, exist_ok=True)
        for name, fn, _ in L.IMAGES:
            hp = work / f"img-{key}-{name}.html"
            hp.write_text(fn(c, pv), encoding="utf-8")
            jobs.append({"html": str(hp), "image": str(d / f"{key}-{name}.jpg"), "w": 1200, "h": 900, "scale": 2, "quality": 88})
        for v, fn in enumerate((L.pin_a, L.pin_b)):
            hp = work / f"pin-{key}-{v + 1}.html"
            hp.write_text(fn(c, pv), encoding="utf-8")
            rel = f"{PINS}/{key}-pin-{v + 1}.jpg"
            jobs.append({"html": str(hp), "image": str(ROOT / rel), "w": 500, "h": 750, "scale": 2, "quality": 90})
            pins.append({"product": key, "image_path": rel, "image_raw_url": L.RAW + rel, **L.pin_copy(key, c, v), "board": c["board"]})
    render(jobs, work)
    (ROOT / PINS / "pins-pending-listing-ids.json").write_text(json.dumps(
        {"note": "Links are added once the listings exist and are active. Do not schedule before then.", "pins": pins}, indent=2) + "\n")

    # print QA on every page of every PDF
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    pal, qa, failed = P.PALETTES[PAL], work / "qa", 0
    qa.mkdir(exist_ok=True)
    report = {"ppi": 300, "files": []}
    for key in CATALOG:
        for size, (w_in, h_in) in {"us-letter": (8.5, 11.0), "a4": (8.27, 11.69)}.items():
            pdf = ROOT / OUT / key / f"{key}-{size}.pdf"
            for old in qa.glob("p-*.png"):
                old.unlink()
            subprocess.run(["pdftoppm", "-r", "300", "-png", str(pdf), str(qa / "p")], check=True)
            w_px, h_px, safe = round(w_in * 300), round(h_in * 300), 75
            box = [safe + 30, safe + 30, w_px - safe - 30, h_px - safe - 30]
            spec = PrintSpec(width_in=w_in, height_in=h_in, ppi=300, safe_zone_in=0.25, max_file_mb=20, text_layers=[
                TextLayer("body ink", box, pal["d"], "#ffffff"), TextLayer("headings", box, pal["a"], "#ffffff"),
                TextLayer("labels", box, pal["b"], "#ffffff"), TextLayer("body ink on tint", box, pal["d"], pal["p"]),
                TextLayer("headings on tint", box, pal["a"], pal["p"]), TextLayer("labels on tint", box, pal["b"], pal["p"])])
            bad, pages = [], sorted(qa.glob("p-*.png"))
            for i, png in enumerate(pages, 1):
                with Image.open(png) as im:
                    im.convert("RGB").save(png, icc_profile=srgb, compress_level=1)
                r = run(png, spec)
                if not r.passed:
                    bad.append({"page": i, "failed": [f"{c.name}: {c.detail}" for c in r.checks if not c.passed]})
            failed += len(bad)
            report["files"].append({"file": str(pdf.relative_to(ROOT)), "pages": len(pages), "pdf_mb": round(pdf.stat().st_size / 1e6, 2),
                                    "passed": not bad, "failures": bad})
            print(pdf.name, len(pages), "PASS" if not bad else "FAIL", flush=True)
    report["passed"] = failed == 0
    out = ROOT / "reports" / "qa" / "2026-12-16-valentines-print-qa.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print("ALL PASS" if failed == 0 else f"{failed} page(s) failed")


def manifest(mid: str) -> None:
    ops = []
    for key, c in CATALOG.items():
        create = {"title": c["title"], "description": description(c), "tags": c["tags"], "taxonomy_id": c["taxonomy_id"],
                  "who_made": "i_did", "when_made": "2020_2026", "ai_assisted": True, "price_usd": c["price"],
                  "cost_snapshot": COST_SNAPSHOT, "cost_key": "digital"}
        ref = f"$ref:ops[{len(ops)}].listing_id"
        group = [("etsy_create_digital_listing", create)]
        for s in ("us-letter", "a4"):
            path = f"{OUT}/{key}/{key}-{s}.pdf"
            group.append(("etsy_upload_file", {"listing_id": ref, "path": path, "file_sha256": file_sha256(ROOT / path), "name": f"{key}-{s}.pdf"}))
        for rank, (name, _, alt) in enumerate(L.IMAGES, 1):
            path = f"{OUT}/{key}/images/{key}-{name}.jpg"
            group.append(("etsy_upload_image", {"listing_id": ref, "path": path, "file_sha256": file_sha256(ROOT / path), "rank": rank,
                                               "alt_text": alt.format(hero=c["hero"], color=L.COLOR[PAL])[:250]}))
        ops += [{"op": op, "niche": NICHE, "payload": p, "payload_sha256": payload_sha256(p)} for op, p in group]
    m = {"manifest_id": mid, "created_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "created_by": "claude",
         "summary": (f"Valentine's Day 2027: {len(CATALOG)} NEW draft listings (6 printables and 1 bundle) in the Party Games and Templates "
                     "categories. Drafts only: the owner ticks 'With an AI generator' in each listing's editor and publishes it. "
                     f"Listing fees ${0.20 * len(CATALOG):.2f} once published."),
         "owner_minutes_estimate": 15, "ops": ops}
    path = ROOT / "releases" / f"{mid}.yaml"
    path.write_text(yaml.safe_dump(m, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    print(path.relative_to(ROOT), len(ops), "ops")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "manifest"])
    ap.add_argument("--work")
    ap.add_argument("--id", default="2026-12-16-valentines")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build(Path(a.work))
    else:
        manifest(a.id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
