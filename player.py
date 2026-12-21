import json
import random
import socket
 
HOST, PORT = "127.0.0.1", 5000
 
Name = "player"+str(random.randint(0,99))
players = []
number_of_players = 0
values_in_the_deck = []
round_number = 0
hand_size = 0
hand = []
other_hands = {}
trump = None
cards_on_the_table = []
first_player = ""
leaderboard = {}
bids = {}
tricks_made = {}


# yoyoyoyyooyyoyoyoyoyyoyoyoy work on your code  
def choose_bid(forbidden_bid):
  # if hand_size == 1:
  #   print(f"{hand=}, {hand_size=}")
  #   input("::::::: press enter to continue")


  bid = -1
  while (bid == -1) or (bid == forbidden_bid):
    bid = random.randint(0, hand_size)
  return bid
 
def choose_card():
  if hand_size == 1:
    return None

  # print(f"{hand=}")
  # print(f"{hand_size=}")
  # print(f"{cards_on_the_table=}, {len(cards_on_the_table)=}")
  # print(f"{leaderboard=}")
  # print(f"{number_of_players=}")
  # print(f"{values_in_the_deck=}")
  # print(f"{trump=}")
  # print(f"{round_number=}/{(number_of_players*3) + (12)}")
  # print("")
  legal_hand = legal(hand)
  idk = len(legal_hand) - 1
  ran = random.randint(0,idk)
  card = legal_hand[ran]
  return card

# yoyoyoyyooyyoyoyoyoyyoyoyoy work on your code 

 
def legal(hand):
    if len(cards_on_the_table) == 0:
        return hand
    out = []
    for card in hand:
      if card[0] == cards_on_the_table[0][0]:
        out.append(card)
    if len(out) == 0 and trump is not None:
        out = []
        for card in hand:
          if card[0] == trump[0]:
            out.append(card)
    if len(out) == 0:
        return hand
    return out
 
 
def handle(msg):
  global name, players, number_of_players, values_in_the_deck, round_number
  global hand_size, hand, other_hands, trump, cards_on_the_table
  global first_player, leaderboard, bids, tricks_made
  kind = msg["type"]
 
  if kind == "name_request":
    return {"name": Name}
  elif kind == "game_start":
    name, players = msg["name"], msg["players"]
    number_of_players = msg["number_of_players"]
    values_in_the_deck = msg["values_in_the_deck"]
    print(f"I am {name}")
  elif kind == "round_start":
    round_number, hand_size = msg["round_number"], msg["hand_size"]
    hand, other_hands, trump = msg["hand"], msg["other_hands"], msg["trump"]
    leaderboard = msg["leaderboard"]
    cards_on_the_table, first_player = [], ""
    bids = {}
    tricks_made = {}
    for p in players:
      bids[p] = -1
      tricks_made[p] = 0
  elif kind == "bid_request":
    bids = msg["bids"]
    return {"bid": choose_bid(msg["forbidden_bid"])}
  elif kind == "bid_made":
    bids = msg["bids"]
  elif kind == "play_request":
    cards_on_the_table = msg["cards_on_the_table"]
    first_player = msg["first_player"]
    return {"card": choose_card()}
  elif kind == "card_played":
    cards_on_the_table = msg["cards_on_the_table"]
    first_player = msg["first_player"]
    if msg["player"] == name and msg["card"] in hand:
      hand.remove(msg["card"])
  elif kind == "trick_over":
    tricks_made = msg["tricks_made"]
    cards_on_the_table = []
  elif kind == "round_over":
    leaderboard = msg["leaderboard"]
  elif kind == "game_over":
    leaderboard = msg["leaderboard"]
    print(f"Winner(s): {msg['winners']}  Points: {leaderboard}")
  return None
 
def main():
  with socket.create_connection((HOST, PORT)) as conn:
    print("Connected, waiting for the game to start")
    for line in conn.makefile("r", encoding="utf-8"):
      msg = json.loads(line)
      reply = handle(msg)
      if reply is not None:
        conn.sendall((json.dumps(reply) + "\n").encode())
      if msg["type"] == "game_over":
        break
 
 
if __name__ == "__main__":
  main()
 
