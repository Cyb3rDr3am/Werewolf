import socket
import sys
import threading
from time import sleep

# import for every roles of the game
from Roles import role
from Roles import seer
from Roles import villager
from Roles import werewolf
from Roles import witch
from Roles import cupid
from Roles import hunter

# import shuffle for random
from random import shuffle


'''***************************************
***** Differents parameters for the game**
******************************************'''

# game has started or not
game_started = False

# used to know who is the admin, the first client to connect becomes the admin (None is the default value if noone is admin)
admin = None

# Amount of players for the game (there are 8 players minimum and 18 maximum)
nb_min_players = 8
nb_max_players = 18

# Timer for each role
time_debat = 60
time_vote = 30
time_cupid = 20
time_werewolf = 20
time_hunter = 20
time_witch = 20
time_seer = 20
time_night = 60

# roles chosen for the game
has_hunter = True
has_cupid = True
has_seer = True
has_witch = True
nb_werewolf = 2

'''********************************************************
********Differents temporary variables for the game********
***********************************************************'''

# Used to know whose turn it is during the game
#turn = "Villager"
turn = "Cupid"

# Used to know if it's daytime or nighttime ("day" / "night")
time = "night"

# List of roles of the game (we can access to client with the name given to the role)
roles = []


'''*******************************************
********Variables used for TCP Connections****
**********************************************'''

# List of connected clients and their respective nickname
clients = []
nicknames = []

# IP of the server and ports for UDP and TCP
host = "0.0.0.0"
UDP_PORT = 1500
TCP_PORT = 1501

# Create a socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
udp_server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Sets REUSEADDR (as a socket option) to 1 on socket
udp_server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# Bind, so server informs operating system that it's going to use given IP and port
s.bind((host, TCP_PORT))
udp_server_socket.bind((host, UDP_PORT))


'''*******************************************
*********************Game Part****************
**********************************************'''

# Function to give role randomly to players at the start of the game
def distribuer_role():
    global roles
    global nb_werewolf
    global has_hunter
    global has_cupid
    global has_seer
    global has_witch
    global nb_min_players
    global nb_max_players
    global clients
    global nicknames
    role_a_distribuer = []
    nb_villager = 0
    if has_hunter:
        role_a_distribuer.append("hunter")
        nb_villager += 1
    if has_cupid:
        role_a_distribuer.append("cupid")
        nb_villager += 1
    if has_seer:
        role_a_distribuer.append("seer")
    if has_witch:
        role_a_distribuer.append("witch")
        
    nb_player = min(nb_max_players, len(clients))
    nb_villager = nb_player - nb_villager - nb_werewolf
    role_a_distribuer += ["werewolf" for i in range(nb_werewolf)]
    role_a_distribuer += ["villager" for i in range(nb_werewolf)]
    shuffle(role_a_distribuer)
    for i in range(len(role_a_distribuer)):
        role = role_a_distribuer[i]
        if role == "hunter":
            roles.append(hunter.Hunter(nicknames[i]))
        elif role == "cupid":
            roles.append(cupid.Cupid(nicknames[i]))
        elif role == "seer":
            roles.append(seer.Seer(nicknames[i]))
        elif role == "witch":
            roles.append(witch.Witch(nicknames[i]))
        elif role == "werewolf":
            roles.append(werewolf.Werewolf(nicknames[i]))
        else:
            roles.append(villager.Villager(nicknames[i]))
        target_message_client(clients[i], f"You are {str(role)}\n".encode("utf8"))



# Game function used to play the game until the end
def game():
    pass



'''********************************************
*******************TCP PART********************
***********************************************'''
# This makes the server listen to new connections
s.listen(1)
print(f"\nListening for connections on {host}:{UDP_PORT}...")
print(f"Listening for connections on {host}:{TCP_PORT}...\n")

# Send a message to a particular client (message must be encoded)
def target_message_client(client, message):
    client.send(message)


# Send a message to a particular role (message must be encoded and role a string of the role)
def target_message_role(message, role):
    if role=="Hunter":
        for role in roles:
            if role.strRole=="Hunter":
                nameClient = role.name
                indexName = nicknames.index(nameClient)
                client = clients[indexName]
                target_message_client(message, client)
    elif role=="Seer":
        for role in roles:
            if role.strRole=="Seer":
                nameClient = role.name
                indexName = nicknames.index(nameClient)
                client = clients[indexName]
                target_message_client(message, client)
    elif role=="Werewolf":
        for role in roles:
            if role.strRole=="Werewolf":
                nameClient = role.name
                indexName = nicknames.index(nameClient)
                client = clients[indexName]
                target_message_client(message, client)
    elif role=="Witch":
        for role in roles:
            if role.strRole=="Seer":
                nameClient = role.name
                indexName = nicknames.index(nameClient)
                client = clients[indexName]
                target_message_client(message, client)
    elif role=="Cupid":
        for role in roles:
            if role.strRole=="Cupid":
                nameClient = role.name
                indexName = nicknames.index(nameClient)
                client = clients[indexName]
                target_message_client(message, client)

# Send a message to every connected clients (message must be encoded)
def broadcast_message(message):
    for client in clients:
        client.send(message)


# Remove a client from the game
def remove_client(client, address):
    global admin
    # we check if the client was already connected to the chat or not,
    # if yes we remove him and alert others from disconnection
    if client in clients:
        index = clients.index(client)
        nickname = nicknames[index]

        for role in roles:
            if role.name==nickname:
                roles.remove(role)
        clients.remove(client)

        #management of the new admin if the admin leaves
        if len(clients)==0:
            admin = None
        elif len(clients)>0 and admin==client:
            admin=clients[0]
            nickNewAdmin=nicknames[1]
            print(f"{nickNewAdmin} becomes the new administrator of the game.")
            broadcast_message(f"{nickNewAdmin} becomes the new administrator of the game.\n".encode("utf8"))

        print(f"{nickname} left the chat !")
        broadcast_message(f"{nickname} left the chat !\n".encode("utf8"))
        nicknames.remove(nickname)
    print(f"Connection lost with a client: {str(address)}.")
    client.close()


# Handle the messages coming from the differents clients
def handle(client, address):
    global admin
    nicknameGiven = False
    while True:
        try:
            # asking for the name of the client
            if not nicknameGiven:
                nickname = client.recv(1024).decode("utf8")
                nicknames.append(nickname)
                clients.append(client)

                #if nickname == "Alex":
                #    roles.append(cupid.Cupid(nickname))
                #if nickname == "Oui":
                #    roles.append(hunter.Hunter(nickname))

                print(f"{nickname} joined the chat !")
                target_message_client(client, "Connected to the server!\n".encode("utf8"))
                broadcast_message(f"{nickname} joined the chat !\n".encode("utf8"))

                if admin is None:
                    admin = client
                    target_message_client(client, "You are the administrator of the game\n".encode("utf8"))
                
                nicknameGiven = True

            # name is given, asking for messages to chat
            else:
                message = client.recv(1024)
                containMessage = message.decode("utf8").split(": ")[1]
                indexClient = clients.index(client)
                nicknameClient = nicknames[indexClient]

                # We check if the message is a command or not
                # here it means it's a command
                if len(message) > 0 and containMessage.startswith("!"):
                    print("Command coming from ", nicknameClient)
                    cmdhandler(containMessage[1:], client)
                # here it's just a simple message
                else:
                    msg=message.decode("utf8")
                    msg=msg+"\n"
                    message=msg.encode("utf8")

                    #manage the message during the started game
                    if game_started:
                        
                        #we get the role of the current client
                        for role in roles:
                            if role.name==nicknameClient:
                                roleClient=role.strRole

                        #we check if the current client is alive or not
                        #if he's alive, we manage his message. Otherwise, we just deny him from talking
                        if roleClient.alive:
                            # if the turn of the game is a certain role, we allow or not to talk with other people of the same role
                            if turn=="Werewolf":
                                if roleClient=="Werewolf":
                                    target_message_role(message, "Werewolf")
                                else:
                                    target_message_client(client, "You are sleeping, You can't talk to others !\n".encode("utf8"))
                            elif turn=="Seer":
                                if roleClient=="Seer":
                                    target_message_client(client, "You are the only seer of the game, you can't talk to anyone for the moment !\n".encode("utf8"))
                                else:
                                    target_message_client(client, "You are sleeping, You can't talk to others !\n".encode("utf8"))
                            elif turn=="Witch":
                                if roleClient=="Witch":
                                    target_message_client(client, "You are the only witch of the game, you can't talk to anyone for the moment !\n".encode("utf8"))
                                else:
                                    target_message_client(client, "You are sleeping, You can't talk to others !\n".encode("utf8"))
                            elif turn=="Cupid":
                                if roleClient=="Cupid":
                                    target_message_client(client, "You are the only cupid of the game, you can't talk to anyone for the moment !\n".encode("utf8"))
                                else:
                                    target_message_client(client, "You are sleeping, You can't talk to others !\n".encode("utf8"))
                            elif turn=="Hunter":
                                if roleClient=="Seer":
                                    target_message_client(client, "You are dying, you can't talk, you can only shoot at someone !\n".encode("utf8"))
                                else:
                                    target_message_client(client, "You are sleeping, You can't talk to others !\n".encode("utf8"))
                            elif turn=="Villager":
                                broadcast_message(message)
                                
                        else:
                            target_message_client(client, "You are dead, deads don't talk !\n".encode("utf8"))
                    
                    # game isn't started, we can talk as we want
                    elif not game_started:
                        broadcast_message(message)
                

        #client has disconnected, we remove him
        except:
            remove_client(client, address)
            break


# TCP function used to listen connection from clients and connect them to the server
def tcp():
    while True:
        client, address = s.accept()
        print(f"Connected with {str(address)}")

        thread = threading.Thread(
            target=handle,
            args=(
                client,
                address,
            ),
        )
        thread.start()


'''********************************************
*******************UDP PART********************
***********************************************'''

# UDP function used to give to clients the fact that we are a werewolf server
def udp():
    while True:
        receivedMessage = udp_server_socket.recvfrom(1024)

        if receivedMessage[0] == b"Werewolf?":
            print(f'Answer to {receivedMessage[1][0]}:{receivedMessage[1][1]} \n "I am a werewolf server"\n')
            udp_server_socket.sendto(b"I am a werewolf server", receivedMessage[1])


'''********************************************
*******************Command Handler*************
***********************************************'''

# function to handle the commands starting with a '!'
def cmdhandler(cmd, client):
    cmdarg = cmd.split(" ")
    global time_night
    global time_cupid
    global time_witch
    global time_seer
    global time_hunter
    global time_werewolf
    global time_debat
    global time_vote
    global has_witch
    global has_cupid
    global has_seer
    global has_hunter
    global nb_werewolf
    global nb_max_players
    global nb_min_players
    global game_started
    if cmdarg[0] == "setwitch":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setwitch takes 1 parameter : 0 or 1\n".encode("utf8"))
            elif cmdarg[1] == "1":
                target_message_client(client, "You enabled witch in this game\n".encode("utf8"))
                has_witch = True
            elif cmdarg[1] == "0":
                target_message_client(client, "You disabled witch in this game\n".encode("utf8"))
                has_witch = False
            else:
                target_message_client(client, "setwitch takes 1 parameter : 0 or 1\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setcupid":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setcupid takes 1 parameter : 0 or 1\n".encode("utf8"))
            elif cmdarg[1] == "1":
                target_message_client(client, "You enabled cupid in this game\n".encode("utf8"))
                has_cupid = True
            elif cmdarg[1] == "0":
                target_message_client(client, "You disabled cupid in this game\n".encode("utf8"))
                has_cupid = False
            else:
                target_message_client(client, "setcupid takes 1 parameter : 0 or 1\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setseer":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setseer takes 1 parameter : 0 or 1\n".encode("utf8"))
            elif cmdarg[1] == "1":
                target_message_client(client, "You enabled seer in this game\n".encode("utf8"))
                has_seer = True
            elif cmdarg[1] == "0":
                target_message_client(client, "You disabled seer in this game\n".encode("utf8"))
                has_seer = False
            else:
                target_message_client(client, "setseer takes 1 parameter : 0 or 1\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "sethunter":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "sethunter takes 1 parameter : 0 or 1\n".encode("utf8"))
            elif cmdarg[1] == "1":
                target_message_client(client, "You enabled hunter in this game\n".encode("utf8"))
                has_hunter = True
            elif cmdarg[1] == "0":
                target_message_client(client, "You disabled hunter in this game\n".encode("utf8"))
                has_hunter = False
            else:
                target_message_client(client, "sethunter takes 1 parameter : 0 or 1\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setwerewolf":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setwerewolf takes 1 parameter : 1 to 3\n".encode("utf8"))
            elif cmdarg[1] in ["1", "2", "3"]:
                target_message_client(client, f"You will now have {cmdarg[1]} in this game \n".encode("utf8"))
                nb_werewolf = int(cmdarg[1])
            else:
                target_message_client(client, "setwerewolf takes 1 parameter : 1 to 3\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setmaxplayer":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setmaxplayer takes 1 parameter : 8 to 18\n".encode("utf8"))
            elif cmdarg[1] in ["8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18"]:
                if nb_max_players < nb_min_players:
                    target_message_client(
                        client, "The number of min player is higher than the max player\n".encode("utf8")
                    )
                nb_max_players = int(cmdarg[1])
            else:
                target_message_client(client, "setmaxplayer takes 1 parameter : 8 to 18\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setminplayer":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setminplayer takes 1 parameter : 8 to 18\n".encode("utf8"))
            elif cmdarg[1] in ["8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18"]:
                if int(cmdarg[1]) > nb_max_players:
                    target_message_client(
                        client, "The number of min player is higher than the max player\n".encode("utf8")
                    )
                nb_min_players = int(cmdarg[1])
            else:
                target_message_client(client, "setminplayer takes 1 parameter : 8 to 18\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setdebattime":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setdebattime take 1 parameter 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"This game will now have {cmdarg[1]} seconds to debate\n".encode("utf8"))
                time_debat = int(cmdarg[1])
            else:
                target_message_client(client, "setdebattime takes 1 parameter : 20 to 300\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setvotetime":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setvotetime takes 1 parameter : 20 to 60\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 60:
                target_message_client(client, f"This game will now have {cmdarg[1]} seconds to vote\n".encode("utf8"))
                time_vote = int(cmdarg[1])
            else:
                target_message_client(client, "setvotetime takes 1 parameter : 20 to 60\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setnighttime":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setnighttime takes 1 parameter : 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"This game will now have {cmdarg[1]} seconds of night\n".encode("utf8"))
                time_night = int(cmdarg[1])
                time_witch = time_seer = time_werewolf = time_night // 3
            else:
                target_message_client(client, "setnighttime takes 1 parameter : 20 to 300\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setwerewolftime":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setwerewolftime takes 1 parameter : 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"Werewolves will now have {cmdarg[1]} seconds to choose their target\n".encode("utf8"))
                time_werewolf = int(cmdarg[1])
            else:
                target_message_client(client, "setwerewolftime takes 1 parameter : 20 to 300\n".encode("utf8"))
    elif cmdarg[0] == "setseertime":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setseertime takes 1 parameter : 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"The seer will now have {cmdarg[1]} seconds to choose his target\n".encode("utf8"))
                time_seer = int(cmdarg[1])
            else:
                target_message_client(client, "setseertime takes 1 parameter : 20 to 300\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setwitchtime":
        if client==admin:
            if game_started:
                target_message_client(client, "The game has already started\n".encode("utf8"))
            elif len(cmdarg) != 2:
                target_message_client(client, "setwitchtime takes 1 parameter : 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"The witch will now have {cmdarg[1]} seconds to choose what she want to do\n".encode("utf8"))
                time_witch = int(cmdarg[1])
            else:
                target_message_client(client, "setwitchtime takes 1 parameter : 20 to 300\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "setcupidtime":
        print(cmdarg)
        print(game_started)
        print(client)
        if client==admin:
            if game_started:
                target_message_client(
                    client, "Game is started you cannot change the parameter of the game\n".encode("utf8")
                )
            elif len(cmdarg) != 2:
                target_message_client(client, "setcupidtime take 1 parameter 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"The cupid will now have {cmdarg[1]} seconds to send love arrows\n".encode("utf8"))
                time_cupid = int(cmdarg[1])
            else:
                target_message_client(client, "setcupidtime takes 1 parameter : 20 to 300\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "sethuntertime":
        if client==admin:
            if game_started:
                target_message_client(
                    client, "Game is started you cannot change the parameter of the game\n".encode("utf8")
                )
            elif len(cmdarg) != 2:
                target_message_client(client, "sethuntertime takes 1 parameter : 20 to 300\n".encode("utf8"))
            elif cmdarg[1].isnumeric() and int(cmdarg[1]) >= 20 and int(cmdarg[1]) <= 300:
                target_message_client(client, f"The hunter will now have {cmdarg[1]} seconds to choose his target\n".encode("utf8"))
                time_hunter = int(cmdarg[1])
            else:
                target_message_client(client, "sethuntertime takes 1 parameter : 20 to 300\n".encode("utf8"))
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "start":
        if client==admin:
            if game_started:
                target_message_client(client, "Game is already started\n".encode("utf8"))
            elif len(clients) < nb_min_players:
                target_message_client(client, "Not enough players to start the game\n".encode("utf8"))
            else:
                game_started = True
                for p in clients:
                    target_message_client(p, "Game started\n".encode("utf8"))
                distribuer_role()
        else:
            target_message_client(client, "You are not allowed to use this command.\n".encode("utf8"))
    elif cmdarg[0] == "info":
        target_message_client(
            client,
            "nb_min_players: {}\nnb_max_players: {}\ntime_debat: {}\ntime_vote: {}\ntime_night: {}\ntime_werewolf: {}\
\ntime_seer: {}\ntime_witch: {}\ntime_cupid: {}\ntime_hunter: {}\nhas_cupid: {}\nhas_hunter: {}\nhas_witch: {}\nhas_seer: {}\nnumber of werewolf: {}\ngame started: {}\n".format(
                nb_min_players,
                nb_max_players,
                time_debat,
                time_vote,
                time_night,
                time_werewolf,
                time_seer,
                time_witch,
                time_cupid,
                time_hunter,
                has_cupid,
                has_hunter,
                has_witch,
                has_seer,
                nb_werewolf,
                game_started,
            ).encode(
                "utf8"
            ),
        )
    elif cmdarg[0] == "playerAlive":
        if game_started:
            target_message_client(
                client, "game is not started, you cannot use this command for the moment\n".encode("utf8")
            )

        else:
            message = ""
            for i in range(0, len(nicknames)):
                message+=f"[{i}] {nicknames[i]}\n"

            target_message_client(client, message.encode("utf8"))
    elif cmdarg[0] == "help":
        adminListCmds = ["start", "setmaxplayer", "setminplayer", "setdebattime", "setvotetime", "setnighttime", "setwitch", "setwitchtime", "setseer", "setseertime", "setcupid", "setcupidtime", "sethunter", "sethuntertime", "setwerewolf", "setwerewolftime"]
        listCmds = ["help", "info"]
        listGameCmds = ["playerAlive", "vote", "sendArrows", "msgLover", "usePoisonPotion", "useHealingPotion"]

        if client==admin:
            adminCmdsMessage = "Admin commands: "
            l = len(listCmds)
            for i in range(0, l):
                print(i)
                adminCmdsMessage += f"{adminListCmds[i]}"
                if i < l-1:
                    adminCmdsMessage += ", "
            
            adminCmdsMessage += "\n"
            target_message_client(client, adminCmdsMessage.encode("utf8"))

        baseCmdsMessage = "Base commands: "
        l = len(listCmds)
        for i in range(0, l):
            print(i)
            baseCmdsMessage += f"{listCmds[i]}"
            if i < l-1:
                baseCmdsMessage += ", "
        
        baseCmdsMessage += "\n"
        target_message_client(client, baseCmdsMessage.encode("utf8"))

        gameCmdsMessage = "In game commands: "
        l = len(listGameCmds)
        for i in range(0, l):
            print(i)
            gameCmdsMessage += f"{listGameCmds[i]}"
            if i < l-1:
                gameCmdsMessage += ", "
        
        gameCmdsMessage += "\n"
        target_message_client(client, gameCmdsMessage.encode("utf8"))
    elif cmdarg[0] == "msgLover":
        if game_started:
            index = clients.index(client)
            clientName = nicknames[index]
                
            for role in roles:
                if role.name == clientName:
                    roleClient = role
                    break

            if roleClient.inLove == "":
                    target_message_client(client, "You need to be a lover to use this command\n".encode("utf8"))
            else:
                if cmdarg[1] is not None:
                    index2 = nicknames.index(roleClient.inLove)
                    client2 = clients[index2]

                    target_message_client(client2, f"[<3] {clientName} : {cmdarg[1]}\n".encode("utf8"))
                    target_message_client(client, f"[<3] {clientName} : {cmdarg[1]}\n".encode("utf8"))
                else:
                    target_message_client(client, "You need to enter a message for your lover to receive\n".encode("utf8"))
        else:
            target_message_client(client, "The game is not currently started\n".encode("utf8"))
    elif cmdarg[0] == "sendArrows":
        if game_started:
            index = clients.index(client)
            clientName = nicknames[index]

            for role in roles:
                if role.name == clientName:
                    roleClient = role
                    break

            if roleClient.strRole == "Cupid":
                if roleClient.arrowsSent:
                    target_message_client(client, "Your quiver is empty\n".encode("utf8"))
                else:
                    if turn == "Cupid":

                        if len(cmdarg) == 3:
                            cLen = len(clients)-1
                            if (cmdarg[1].isnumeric() and cmdarg[2].isnumeric()):
                                if (int(cmdarg[1]) >= 0 and int(cmdarg[1]) <= cLen) and (int(cmdarg[2]) >= 0 and int(cmdarg[2]) <= cLen):
                                    lover1 = nicknames[int(cmdarg[1])]
                                    lover2 = nicknames[int(cmdarg[2])]

                                    for i in range(len(roles)):
                                        if roles[i].name == lover1:
                                            roles[i].inLove = lover2
                                        elif roles[i].name == lover2:
                                            roles[i].inLove = lover1
                                    roleClient.arrowsSent = True

                                    lover1index = nicknames.index(lover1)
                                    lover2index = nicknames.index(lover2)
                                    lover1client = clients[lover1index]
                                    lover2client = clients[lover2index]

                                    target_message_client(lover1client, f"<3 You fall in love with *{lover2}*. You need to be the last one alive with your lover from now !\n".encode("utf8"))
                                    target_message_client(lover2client, f"<3 You fall in love with *{lover1}*. You need to be the last one alive with your lover from now !\n".encode("utf8"))
                                else:
                                    target_message_client(client, f"The chosen IDs need to be between 0 and {cLen}\n".encode("utf8"))
                            else:
                                target_message_client(client, "The parameters need to be IDs of players (!playerAlive)\n".encode("utf8"))  
                        else:
                             target_message_client(client, "You need 2 parameters for this command to work\n".encode("utf8"))  
                    else:
                        target_message_client(client, "You can't \n".encode("utf8"))
            else:
                target_message_client(client, "You are not cupid\n".encode("utf8"))
        else:
            target_message_client(client, "The game is not currently started\n".encode("utf8"))
    else:
        print("here")
        print(cmdarg[0])
        target_message_client(client, "unknown command\n".encode("utf8"))
        # broadcast_message("unknow command".encode('ascii'))
        # target_message_client(client,"unknow command".encode('ascii'))
        # broadcast_message("commande inconnu".encode('ascii'))

udp_thread = threading.Thread(target = udp, args = ())
udp_thread.daemon = True
udp_thread.start()

tcp_thread = threading.Thread(target = tcp, args = ())
tcp_thread.start()