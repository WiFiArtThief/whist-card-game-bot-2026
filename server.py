import json
import os
import random
import socket
import sys
import threading
import time
 
from logger import LogMessage, ERROR, DEBUG, INFO
 
HOST, PORT = "127.0.0.1", 5000
MIN_PLAYERS, MAX_PLAYERS = 1, 6
TURN_TIMEOUT = 60
NAME_TIMEOUT = 5
MAX_NAME_LENGTH = 20
 
SUITS = ["♡", "♢", "♠", "♣"]
RANKS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
LOWEST_CARD = {1:"J", 2:"10", 3: "9", 4: "6", 5: "5", 6: "3"}
 
 
def card_values(number_of_players):
  return RANKS[RANKS.index(LOWEST_CARD[number_of_players]):]
 
def make_starting_deck(number_of_players):
  deck = []
  for s in SUITS:
    for v in card_values(number_of_players):
      deck.append(f"{s} {v}")
  return deck
 
def rounds(n):
  return [1] * n + list(range(2, 8)) + [8] * n + list(range(7, 1, -1)) + [1] * n
 
def deal_cards(number_of_players, hand_size):
  deck = make_starting_deck(number_of_players)
  random.shuffle(deck)
  hands = []
  for _ in range(number_of_players):
    hand = []
    for _ in range(hand_size):
      hand.append(deck.pop())
    hands.append(hand)
  if hand_size != 8:
    trump = deck.pop()
  else:
    trump = None
  return hands, trump
 
def legal_cards(hand, cards_on_table, trump):
  if not cards_on_table:
    return list(hand)
  wanted = [cards_on_table[0].split()[0]]
  if trump:
    wanted.append(trump.split()[0])
  for suit in wanted:
    matching = []
    for c in hand:
      if c.split()[0] == suit:
        matching.append(c)
    if matching:
      return matching
  return list(hand)
 
def winner_of_trick(cards_on_table, trump):
  led = cards_on_table[0].split()[0]
  if trump:
    trump_suit = trump.split()[0]
  else:
    trump_suit = None
 
  def strength(i):
    suit, value = cards_on_table[i].split()
    return (suit == trump_suit, suit == led, RANKS.index(value))
 
  return max(range(len(cards_on_table)), key=strength)
 
def est_cal_points(bid, made):
  if bid == made:
    return "+" + str(bid + 5)
  else:
    return -1*(abs(bid-made))
 
 
def open_listener():
  server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
  server.bind((HOST, PORT))
  server.listen()
  return server
 
def unique_name(wanted, taken):
  if wanted not in taken:
    return wanted
  number = 1
  while f"{wanted}{number}" in taken:
    number += 1
  return f"{wanted}{number}"
 
 
class Player:
 
  def __init__(self, conn):
    self.name = "a new player"
    self.connect(conn)
 
  def connect(self, conn):
    conn.settimeout(TURN_TIMEOUT)
    self.conn = conn
    self.reader = conn.makefile("r", encoding="utf-8")
    self.alive = True
 
  def send(self, message):
    if not self.alive:
      return
    try:
      self.conn.sendall((json.dumps(message) + "\n").encode())
    except OSError:
      self.drop()
 
  def ask(self, message):
    self.send(message)
    if not self.alive:
      return None
    try:
      line = self.reader.readline(10_000)
    except (OSError, UnicodeError):
      line = ""
    if not line:
      self.drop()
      return None
    try:
      return json.loads(line)
    except ValueError:
      return None
 
  def ask_name(self, taken):
    self.conn.settimeout(NAME_TIMEOUT)
    reply = self.ask({"type": "name_request", "message": "what is your name"})
    if not self.alive:
      return False
    self.conn.settimeout(TURN_TIMEOUT)
    if isinstance(reply, dict):
      wanted = reply.get("name")
    else:
      wanted = None
    if not isinstance(wanted, str):
      wanted = ""
    wanted = " ".join(wanted.split())[:MAX_NAME_LENGTH] or "player"
    self.name = unique_name(wanted, taken)
    return True
 
  def close(self):
    try:
      self.conn.shutdown(socket.SHUT_RDWR)
    except OSError:
      pass
    self.conn.close()
 
  def drop(self):
    if self.alive:
      print(f"{self.name} disconnected or timed out")
      self.alive = False
      self.close()
 
  def still_connected(self):
    self.conn.setblocking(False)
    try:
      return self.conn.recv(1, socket.MSG_PEEK) != b""
    except BlockingIOError:
      return True
    except OSError:
      return False
    finally:
      self.conn.settimeout(TURN_TIMEOUT)
 
 
def end_game(players):
  print("Game ended. Disconnecting all players.")
  for p in list(players):
    p.close()
  sys.stdout.flush()
  os._exit(0)
 
def watch_for_end(players):
  while True:
    try:
      command = input()
    except EOFError:
      return
    if command.strip().lower() == "end":
      end_game(players)
 
 
def wait_for_players():
  server = open_listener()
  server.settimeout(0.2)
  players, started = [], threading.Event()
  lock = threading.Lock()
  number_of_player = 0
 
  def update_lobby():
    nonlocal number_of_player
    still_here = []
    for p in players:
      if p.still_connected():
        still_here.append(p)
    players[:] = still_here
    if len(players) != number_of_player:
      number_of_player = len(players)
      print(f"number_of_player: {number_of_player}")
 
  def lobby_loop():
    while not started.is_set():
      try:
        conn, _ = server.accept()
      except socket.timeout:
        conn = None
      with lock:
        if started.is_set():
          if conn:
            conn.close()
          break
        update_lobby()
        if conn:
          if len(players) >= MAX_PLAYERS:
            conn.close()
          else:
            newcomer = Player(conn)
            taken_names = []
            for p in players:
              taken_names.append(p.name)
            if newcomer.ask_name(taken_names):
              print(f"{newcomer.name} joined")
              players.append(newcomer)
              update_lobby()
            else:
              newcomer.close()
              print("A connection was rejected: it did not give a name in time")
 
  thread = threading.Thread(target=lobby_loop, daemon=True)
  thread.start()
  print(f'Listening on {HOST}:{PORT}. Type "go" to start or "end" to quit.')
 
  while not started.is_set():
    command = input().strip().lower()
    if command == "end":
      with lock:
        end_game(players)
    if command != "go":
      continue
    with lock:
      update_lobby()
      if len(players) >= MIN_PLAYERS:
        started.set()
      else:
        print(f"Need at least {MIN_PLAYERS} players, have {len(players)}")
 
  thread.join()
  server.close()
  return players
 
 
def wait_for_replacement(player, catch_up):
  while not player.alive:
    print(f"Game paused: waiting for {player.name} to reconnect (run player.py)")
    server = open_listener()
    conn, _ = server.accept()
    server.close()
    player.connect(conn)
    for message in catch_up:
      player.send(message)
  print(f"{player.name} is back, game resumed")
 
 
def broadcast(players, message):
  for p in players:
    p.send(message)
 
def get_bid(player, bids, hand_size, forbidden, ensure_connected):
  error = None
  if forbidden is not None:
    error = f"you are last to play, you can't bid {forbidden}"
  while True:
    ensure_connected()
    reply = player.ask({"type": "bid_request", "bids": bids, "hand_size": hand_size, "forbidden_bid": forbidden, "message": error or "what do you bid"})
    if isinstance(reply, dict):
      bid = reply.get("bid")
    else:
      bid = None
    if type(bid) is int and 0 <= bid <= hand_size and bid != forbidden:
      return bid
    if not player.alive:
      continue
    print(f"  {player.name} made an illegal bid ({bid}), asking again")
    time.sleep(1)
    error = f"illegal bid {bid}, bid 0 to {hand_size}"
    if forbidden is not None:
      error += f" but not {forbidden}"
 
def get_card(player, hand, table, trump, first_player, blind, ensure_connected):
  legal = legal_cards(hand, table, trump)
  if not table:
    message = "you are first to play"
  else:
    message = "your turn to play"
  while True:
    ensure_connected()
    reply = player.ask({"type": "play_request", "cards_on_the_table": table, "first_player": first_player, "message": message})
    if isinstance(reply, dict):
      card = reply.get("card")
    else:
      card = None
    if not player.alive:
      continue
    if blind:
      return hand[0]
    if card in legal:
      return card
    print(f"  {player.name} illegal card ({card}), the table = {table}")
    time.sleep(1)
    message = f"illegal card {card}, try again"
 
def play_round(players, round_number, hand_size, totals, game_start):
  n = len(players)
  names = []
  for p in players:
    names.append(p.name)
  hands, trump = deal_cards(n, hand_size)
  blind = hand_size == 1
  print(f"\nRound {round_number}: {hand_size} card(s), trump: {trump}")
 
  hand_ls = []
  player_name_width = 0
  for player_name in names:
    if len(player_name) > player_name_width:
      player_name_width = len(player_name)
  for name, cards in zip(names, hands):
    hand_ls.append(f"  {name:<{player_name_width}} hand: {{{', '.join(cards)}}}")
 
  long_length = 0
  for i in range(len(hand_ls)):
    if len(hand_ls[i]) > long_length:
      long_length = len(hand_ls[i])
 
  print(f"  {'Player hands':-^{long_length - 2}}")
  for i in range(len(hand_ls)):
    print(hand_ls[i])
  print(f"  {'Bids':-^{long_length - 2}}")
 
  def round_start(i):
    if blind:
      hand = []
      others = {}
      for j in range(n):
        if j != i:
          others[names[j]] = hands[j]
          hand.extend(hands[j])
    else:
      hand, others = hands[i], {}
    return {"type": "round_start", "round_number": round_number, "hand_size": hand_size, "trump": trump, "hand": hand, "other_hands": others, "leaderboard": totals}
 
  for i, p in enumerate(players):
    p.send(round_start(i))
 
  starter = (round_number - 1) % n
  bids = {}
  for name in names:
    bids[name] = -1
  made = {}
  for name in names:
    made[name] = 0
  table, first = [], ""
 
  def ensure_connected():
    for i, p in enumerate(players):
      if p.alive and not p.still_connected():
        p.drop()
      if p.alive:
        continue
      catch_up = [game_start(p), round_start(i), {"type": "bid_made", "bids": bids}, {"type": "trick_over", "winner": None, "tricks_made": made}]
      if table:
        last = names[(names.index(first) + len(table) - 1) % n]
        catch_up.append({"type": "card_played", "player": last, "card": table[-1],"cards_on_the_table": table, "first_player": first})
      wait_for_replacement(p, catch_up)
      if hand_size == 1:
        left = "hidden (forehead round)"
      else:
        left = f"{{{', '.join(hands[i])}}}"
      print(f"  sent {p.name} hand :{left}, bid: {bids[p.name]} (-1 = not bid yet)")
 
  player_name_width = 0
  for player_name in names:
    if len(player_name) > player_name_width:
      player_name_width = len(player_name)
  for turn in range(n):
    i = (starter + turn) % n
    forbidden = None
    if turn == n - 1:
      bids_so_far = 0
      for b in bids.values():
        if b >= 0:
          bids_so_far += b
      left = hand_size - bids_so_far
      if left >= 0:
        forbidden = left
    bids[names[i]] = get_bid(players[i], bids, hand_size, forbidden, ensure_connected)
    print(f"  {names[i]:<{player_name_width}} bids {bids[names[i]]}")
    broadcast(players, {"type": "bid_made", "bids": bids})
 
  leader = starter
  tricks_in_game_ls = []
  player_name_width = 0
  for player_name in names:
    if len(player_name) > player_name_width:
      player_name_width = len(player_name)
  for trick in range(1, hand_size + 1):
    table = []
    played = {}
    first = names[leader]
    for turn in range(n):
      i = (leader + turn) % n
      card = get_card(players[i], hands[i], table, trump, first, blind, ensure_connected)
      hands[i].remove(card)
      table.append(card)
      played[names[i]] = card
      broadcast(players, {"type": "card_played", "player": names[i], "card": card, "cards_on_the_table": table, "first_player": first})
    leader = (leader + winner_of_trick(table, trump)) % n
    made[names[leader]] += 1
    in_player_order_cards = []
    for name in names:
      in_player_order_cards.append(played[name])
    in_player_order = ", ".join(in_player_order_cards)
    tricks_in_game_ls.append(f"  {names[leader]:<{player_name_width}} won trick {trick:>2}: {{{in_player_order}}}")
    broadcast(players, {"type": "trick_over", "winner": names[leader], "tricks_made": made})
 
  tricks_in_game_ls_length = 0
  for i in range(len(tricks_in_game_ls)):
    if len(tricks_in_game_ls[i]) > tricks_in_game_ls_length:
      tricks_in_game_ls_length = len(tricks_in_game_ls[i])
 
  print(f"  {'Tricks':-^{tricks_in_game_ls_length - 2}}")
  for i in range(len(tricks_in_game_ls)):
    print(tricks_in_game_ls[i])
  print(f"  {'Trick count':-^{tricks_in_game_ls_length - 2}}")
 
  for name in names:
    if bids[name] == made[name]:
      totals[name] += 5 + bids[name]
    else:
      totals[name] -= abs(bids[name] - made[name])
  player_name_width = 0
  for player_name in names:
    if len(player_name) > player_name_width:
      player_name_width = len(player_name)
  for turn in range(n):
    i = (starter + turn) % n
    est_point = est_cal_points(bids.get(names[i]), made.get(names[i]))
    print(f"  {names[i]:<{player_name_width}} won {made.get(names[i])} tricks, ({est_point})")
 
  good_totals = []
  for i in totals:
    good_totals.append(f"{i}:{totals[i]}")
  points_output =f"  points: "
  for i in range(len(good_totals)):
    points_output += good_totals[i]
    if i != len(good_totals) - 1:
      points_output += ", "
 
  print(f"  {'Points':-^{len(points_output) - 2}}")
  print(points_output)
  print(f"  {'-' * (len(points_output) - 2)}")
 
  broadcast(players, {"type": "round_over", "leaderboard": totals})
 
def main():
  players = wait_for_players()
  threading.Thread(target=watch_for_end, args=(players,), daemon=True).start()
  n = len(players)
  totals = {}
  for p in players:
    totals[p.name] = 0
  def game_start(p):
    return {"type": "game_start", "name": p.name, "players": list(totals), "number_of_players": n, "values_in_the_deck": card_values(n)}
 
  for p in players:
    p.send(game_start(p))
 
  for round_number, hand_size in enumerate(rounds(n), start=1):
    play_round(players, round_number, hand_size, totals, game_start)
 
  winners = []
  for name, pts in totals.items():
    if pts == 0:
      winners.append(name)
  if not winners:
    best = max(totals.values())
    winners = []
    for name, pts in totals.items():
      if pts == best:
        winners.append(name)
 
  good_final = []
  for i in totals:
    good_final.append(f"{i}:{totals[i]}")
  points_output =f"Final points: "
  for i in range(len(good_final)):
    points_output += good_final[i]
    if i != len(good_final) - 1:
      points_output += ", "
  winners_output = f"Winner(s): {', '.join(winners)}"
 
  print(f"\n{'-' * (len(points_output))}")
  print(points_output)
  print(winners_output)
  print(f"{'-' * (len(points_output))}")
 
  broadcast(players, {"type": "game_over", "winners": winners, "leaderboard": totals})
  for p in players:
    p.close()
 
 
if __name__ == "__main__":
  main()
 
