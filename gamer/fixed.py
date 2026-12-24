from typing import List

from hand_rank import hand_rank

def calculate_action(community_cards: List[str], hole_cards: List[str], currentPotValue: int, raiseAmounts: List[int]) -> str:
    # Combine community cards and hole cards
    all_cards = community_cards + hole_cards

    # Determine the strength of the hand
    hand_strength = evaluate_hand_strength(all_cards, hole_cards)
    raisedBy = max(raiseAmounts) if raiseAmounts else 0
    betsBeenMade = raisedBy != 0

    # Calculate the pot odds
    call_amount = raisedBy
    pot_odds = call_amount / (currentPotValue + call_amount)

    # Estimate the probability of winning based on hand strength
    win_probability = hand_strength / 9

    print("\n\n\n")

    print('community_cards', community_cards)
    print('hole_cards', hole_cards)
    print('currentPotValue', currentPotValue)
    print('raiseAmounts', raiseAmounts)
    print('hand_strength', hand_strength)
    print('raisedBy', raisedBy)
    print('betsBeenMade', betsBeenMade)
    print('call_amount', call_amount)
    print('pot_odds', pot_odds / 2)
    print('win_probability', win_probability)

    print("\n\n\n")


    # Make a decision based on hand strength and pot odds
    if not community_cards:
        # Pre-flop
        if hand_strength < 1.45:
            return "fold"
        if betsBeenMade:
            if win_probability > pot_odds / 2:
                return "call"
            else:
                return "fold"
        return "call"
    else:
        # Post-flop
        if betsBeenMade:
            if win_probability > pot_odds:
                return "call"
            else:
                return "fold"
        else:
            return "check"
  

# How far to call with each hand, from high card to straight flush. These are not the hand ranks:
# three of a kind already wins often enough to call an all-in, and nothing above it may call less.
CALL_WEIGHT = (1, 2, 3, 7, 7, 7, 7, 8, 9)

def evaluate_hand_strength(cards: List[str], hole_cards: List[str]) -> float:
    # Convert cards to a format suitable for evaluation
    formatted_cards = [card.split('-') for card in cards]
    ranks = [rank for rank, _ in formatted_cards]
    suits = [suit for _, suit in formatted_cards]
    rank_values = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
    numeric_ranks = [rank_values[str(rank)] for rank in ranks]

    # Before the flop only the hole card value counts.
    hand_value = 1
    if len(cards) >= 5:
        hand_value = CALL_WEIGHT[hand_rank(list(zip(numeric_ranks, suits)))[0]]

    hole_card_ranks = [rank_values[card.split('-')[0]] for card in hole_cards]
    hole_card_suits = [card.split('-')[1] for card in hole_cards]

    high_card = max(hole_card_ranks)
    low_card = min(hole_card_ranks)

    # Calculate the value of the hole cards (0-1) based on their ranks and suits
    hole_card_value = 0
    if hole_card_suits[0] == hole_card_suits[1]:
        if high_card == 14:  # Ace
            hole_card_value = 0.9
        elif high_card >= 12:  # Queen or higher
            hole_card_value = 0.8 - (high_card - 12) * 0.05
        elif high_card >= 8:  # Ten or higher
            hole_card_value = 0.6 - (high_card - 8) * 0.05
        else:
            hole_card_value = 0.4 - (high_card - 2) * 0.03
    elif abs(high_card - low_card) <= 4:
        if high_card == 14:  # Ace
            hole_card_value = 0.8
        elif high_card >= 12:  # Queen or higher
            hole_card_value = 0.7 - (high_card - 12) * 0.05
        elif high_card >= 8:  # Ten or higher
            hole_card_value = 0.5 - (high_card - 8) * 0.05
        else:
            hole_card_value = 0.3 - (high_card - 2) * 0.03
    else:
        if high_card == 14:  # Ace
            hole_card_value = 0.7
        elif high_card >= 12:  # Queen or higher
            hole_card_value = 0.6 - (high_card - 12) * 0.1
        elif high_card >= 8:  # Ten or higher
            hole_card_value = 0.4 - (high_card - 8) * 0.05
        else:
            hole_card_value = 0.2 - (high_card - 2) * 0.02

    # Add the hand value and the hole card value to get the total hand strength
    total_hand_strength = hand_value + hole_card_value

    return total_hand_strength
