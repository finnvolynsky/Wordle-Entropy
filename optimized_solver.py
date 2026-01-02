import math
from collections import defaultdict


# -------------------------------------
# Load word lists
# -------------------------------------

def load_words(path):
    with open(path, "r") as f:
        return [line.strip() for line in f]

ANSWERS = load_words("/Users/finn/Downloads/wordle-answers-alphabetical.txt")
GUESSES = load_words("/Users/finn/Downloads/valid-wordle-words.txt")

Best_Opener = '''
tarse — 5.947 bits
tiare — 5.931 bits
soare — 5.886 bits
roate — 5.883 bits
raise — 5.878 bits
raile — 5.866 bits
reast — 5.865 bits
slate — 5.856 bits
crate — 5.835 bits
salet — 5.835 bits
'''

# -------------------------------------
# Wordle pattern logic
# -------------------------------------

def wordle_pattern(answer, guess):
    """
    Returns base-3 encoded Wordle feedback.
    0 = gray, 1 = yellow, 2 = green
    """
    result = [0] * 5
    used = [False] * 5

    # Green pass
    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = 2
            used[i] = True

    # Yellow pass
    for i in range(5):
        if result[i] == 0:
            for j in range(5):
                if not used[j] and guess[i] == answer[j]:
                    result[i] = 1
                    used[j] = True
                    break

    code = 0
    for r in result:
        code = code * 3 + r

    return code


def parse_feedback(feedback):
    """
    Converts emoji/string feedback to base-3 code.
    Example: bygbb
    """
    mapping = {"b": 0, "y": 1, "g": 2}
    code = 0
    for c in feedback:
        code = code * 3 + mapping[c]
    return code


# -------------------------------------
# Constraint filtering
# -------------------------------------

def filter_answers(possible_answers, guess, feedback_code):
    return [
        w for w in possible_answers
        if wordle_pattern(w, guess) == feedback_code
    ]


# -------------------------------------
# Entropy scoring (guesses vs answers)
# -------------------------------------

def score_guess(guess, possible_answers):
    buckets = defaultdict(int)

    for answer in possible_answers:
        p = wordle_pattern(answer, guess)
        buckets[p] += 1

    total = len(possible_answers)
    entropy = 0.0

    for count in buckets.values():
        prob = count / total
        entropy -= prob * math.log2(prob)

    return entropy


def rank_guesses(guesses, possible_answers, top_n=10, progress_step=100):
    scores = []
    total = len(guesses)

    print(f"\nScoring guesses (0/{total})")

    for i, g in enumerate(guesses, start=1):
        s = score_guess(g, possible_answers)
        scores.append((s, g))

        if i % progress_step == 0 or i == total:
            print(f"Scoring guesses ({i}/{total})")

    scores.sort(reverse=True)
    return scores[:top_n]


def play():
    possible_answers = ANSWERS[:]
    turn = 1

    while True:
        print(f"\nTurn {turn}")
        print(f"Remaining possible answers: {len(possible_answers)}")
        if len(possible_answers) == 1:
            print(f"\nAnswer is forced: {possible_answers[0]}")
            break

        if turn == 1:
            print(Best_Opener)
        else:
            # Use full guess list, entropy over remaining answers
            top = rank_guesses(GUESSES, possible_answers, top_n=10)

            for s, w in top:
                print(f"{w} — {s:.3f} bits")

        guess = input("\nWhich word did you play? ").lower()

        if guess not in GUESSES:
            print("Invalid guess.")
            continue

        feedback = input("Feedback (\n⬛:b\n🟨:y\n🟩:g): ")
        feedback_code = parse_feedback(feedback)

        if feedback == "🟩🟩🟩🟩🟩":
            print("Solved!")
            break

        possible_answers = filter_answers(
            possible_answers,
            guess,
            feedback_code
        )

        if not possible_answers:
            print("No possible answers left — check input.")
            break

        turn += 1

play()