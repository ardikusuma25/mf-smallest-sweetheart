# Smallest Sweetheart: a tiny companion that answers one conversation
# turn under the contest's nine rules.
#
# The program reads one turn from /input/<id>.in - the user's name,
# their mood, the earlier turns and their new message - and writes
# {"reply": ..., "remember": [...]} to /output/<id>.out.
#
# How the reply is built, rule by rule:
# - It opens with the given name exactly as given, followed by a comma,
#   so the name stands as its own word (rule 3).
# - It carries one fixed phrase per mood holding exactly one word of
#   that mood's list and no word of any other mood's list (rule 4).
# - A user line is brought up by the message when the two share a word
#   of three or more characters, ignoring case; the reply then names
#   every name of every brought-up line (rule 5), and names no other
#   name from the history (rule 6): the only names the reply may hold
#   are the given name, the recalled ones, and names the message itself
#   gives - and it uses only the first two kinds.
# - remember holds the given name and every name the message gives
#   (rule 7).
# - If the built reply's words, ignoring case, would repeat the last
#   companion line's words in order, one extra safe word is added
#   (rule 8). No template text holds a banned phrase (rule 9), and the
#   lengths stay far inside rule 2.
import json
import os
import re

WORD = re.compile(r"[^\W_]+")

PHRASE = {
    "happy": "yay, what a bright bit of news",
    "sad": "I am sorry to hear that",
    "tired": "time to rest a little",
    "anxious": "breathe with me, one beat at a time",
    "angry": "that does sound unfair",
    "excited": "woohoo, do tell me more",
    "lonely": "I am right here beside you",
    "bored": "shall we try a riddle",
}


def words(text):
    return WORD.findall(text)


def is_name(token):
    return token != "I" and token[0].isupper()


def names_of(text):
    seen = []
    for tok in words(text):
        if is_name(tok) and tok not in seen:
            seen.append(tok)
    return seen


def answer(turn):
    name = turn["name"]
    mood = turn["mood"]
    history = turn.get("history", [])
    message = turn["message"]

    msg_words = {w.lower() for w in words(message) if len(w) >= 3}

    recalled = []
    last_companion = None
    for line in history:
        if line.startswith("companion: "):
            last_companion = line[len("companion: "):]
        elif line.startswith("user: "):
            text = line[len("user: "):]
            shared = msg_words & {w.lower() for w in words(text) if len(w) >= 3}
            if shared:
                for n in names_of(text):
                    if n not in recalled:
                        recalled.append(n)

    reply = name + ", " + PHRASE[mood]
    extra = [n for n in recalled if n != name]
    if extra:
        reply += ". Thinking of " + " and ".join(extra) + " today"
    reply += "."

    if last_companion is not None:
        prev = [w.lower() for w in words(last_companion)]
        mine = [w.lower() for w in words(reply)]
        if mine == prev:
            reply = reply[:-1] + ", always."

    remember = ["name is " + name]
    for n in names_of(message):
        entry = "mentioned " + n
        if n != name and entry not in remember:
            remember.append(entry)
    return {"reply": reply, "remember": remember}


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for fname in sorted(os.listdir(in_dir)):
        if not fname.endswith(".in"):
            continue
        with open(os.path.join(in_dir, fname), encoding="utf-8") as fh:
            turn = json.load(fh)
        out_name = fname[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
            fh.write(json.dumps(answer(turn), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
