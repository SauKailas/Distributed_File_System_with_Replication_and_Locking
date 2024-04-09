from socket import *
import os

server_addr = "localhost"
server_port = 12002
server_socket = socket(AF_INET,SOCK_STREAM)
server_socket.bind((server_addr, server_port))
server_socket.listen(10)
print ('FILE SERVER is ready to receive...')

file_version_map = {}


def read_write(filename, RW, text, file_version_map):
	if RW == "r":	
		if os.stat(filename).st_size != 0:
			file = open(filename, RW)	
			text_in_file = file.read()	
			if filename not in file_version_map:
				file_version_map[filename] = 0
			return (text_in_file, file_version_map[filename])
		else:
			empty_msg = "EMPTY_FILE"
			return (empty_msg, -1)			


	elif RW == "a+":
		if filename not in file_version_map:
			file_version_map[filename] = 0	
		else:
			file_version_map[filename] = file_version_map[filename] + 1	

		file = open(filename, RW)
		file.write(text)

		print("FILE_VERSION: " + str(file_version_map[filename]))
		return ("Success", file_version_map[filename])


def send_client_reply(response, RW, connection_socket):

	if response[0] == "Success":
		reply = "File successfully written to..." + str(response[1])

		print("Sending file version " + str(response[1]))
		connection_socket.send(reply.encode())

	elif response[1] != -1 and RW == "r":
		connection_socket.send(response[0].encode())

	elif response[1] == -1: 
		reply = response[0]
		connection_socket.send(reply.encode())

	
def main():

	while 1:
		response = ""
		connection_socket, addr = server_socket.accept()

		recv_msg = connection_socket.recv(1024)
		recv_msg = recv_msg.decode()

		if (recv_msg != "") and ("CHECK_VERSION" not in recv_msg) and ("REPLICATE" not in recv_msg):
			filename = recv_msg.split("|")[0]	
			print ("Filename: " + filename)
			RW = recv_msg.split("|")[1]		
			print ("RW: " + RW)
			text = recv_msg.split("|")[2]		
			print ("TEXT: " + text)

			response = read_write(filename, RW, text, file_version_map)	
			send_client_reply(response, RW, connection_socket)

		elif "CHECK_VERSION" in recv_msg:
			client_filename = recv_msg.split("|")[1]
			print("Version check on " + client_filename + "\n")
			if client_filename not in file_version_map:
				file_version_map[client_filename] = 0
			file_version = str(file_version_map[client_filename])
			connection_socket.send(file_version.encode())

		elif "REPLICATE|" in recv_msg:
			rep_filename = recv_msg.split("|")[1]
			rep_text = recv_msg.split("|")[2]
			rep_version = recv_msg.split("|")[3]

			file_version_map[rep_filename] = int(rep_version)

			f = open(rep_filename, 'w')
			f.write(rep_text)
			f.close()
			print(rep_filename + " successfully replicated...\n")


	connection_socket.close()

if __name__ == "__main__":
	main()