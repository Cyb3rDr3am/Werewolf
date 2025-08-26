import java.io.IOException;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.PrintWriter;

import java.net.Socket;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.NetworkInterface;
import java.net.SocketException;
import java.nio.channels.SocketChannel;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Scanner;

import javax.swing.JFrame;

public class Client extends Thread {
    // Colors
    public static final String R = "\033[0m"; // Reset colors
    public static final String P = "\033[1;31m"; // Party color
    public static final String C = "\033[1;94m"; // Client color
    public static final String S = "\033[1;95m"; // Server color
    public static final String F = "\033[0;31m"; // Incorrect color
    public static final String G = "\033[0;32m"; // Correct color
    public static final String Y = "\033[1;93m"; // Commentary color

    // Ports
    public static final int UDP_PORT = 1500;
    public static final int TCP_PORT = 1501;
    public static final int HEADER_LENGTH = 10;

    private static DatagramSocket socket = null;
    public static ArrayList<InetAddress> serversList = new ArrayList<InetAddress>();

    // Iterate through all NetworkInterfaces to find their broadcast address
    public static List<InetAddress> listAllBroadcastAddresses() throws SocketException {
        List<InetAddress> broadcastList = new ArrayList<>();
        Enumeration<NetworkInterface> interfaces 
          = NetworkInterface.getNetworkInterfaces();
        while (interfaces.hasMoreElements()) {
            NetworkInterface networkInterface = interfaces.nextElement();
    
            if (networkInterface.isLoopback() || !networkInterface.isUp()) {
                continue;
            }
    
            networkInterface.getInterfaceAddresses().stream() 
              .map(a -> a.getBroadcast())
              .filter(Objects::nonNull)
              .forEach(broadcastList::add);
        }
        return broadcastList;
    }

    public static void broadcast(String broadcastMessage, InetAddress address) throws IOException {
        System.out.println("["+C+"Client"+R+"]=>["+S+address+":"+UDP_PORT+R+"] Broadcasting UDP packet..");  
        // calling the constructor to create a datagram socket object 
        socket = new DatagramSocket();
        // Enabling the broadcast 
        socket.setBroadcast(true);

        // Putting the message in a packet
        byte[] buffer = broadcastMessage.getBytes();
        DatagramPacket packet = new DatagramPacket(buffer, buffer.length, address, UDP_PORT);

        // Send the packet in broadcast to each server listening to the UDP port 1500
        socket.send(packet);

        System.out.println("|_ ["+C+"Client"+R+"] The packet was sent "+G+"successfully"+R+"!\n");  
    }

    public static void connectTCP(InetAddress IPAddress) {
        final Socket clientSocket;
        final BufferedReader in;
        final PrintWriter out;
        final Scanner sc = new Scanner(System.in);
        try{
            clientSocket = new Socket(IPAddress, TCP_PORT);
            out = new PrintWriter(clientSocket.getOutputStream());
            in = new BufferedReader(new InputStreamReader(clientSocket.getInputStream()));

            Thread sender = new Thread(new Runnable(){
                String msg;
                String name;
                boolean nameGiven=false;
                @Override
                public void run(){
                    while(true){
                        
                        if(!nameGiven){
                            
                            System.out.println(Y+"Please enter your username : "+R);
                            msg = sc.nextLine();
                            out.print(msg);
                            out.flush();
                            nameGiven=true;
                            name=msg;
                        }

                        msg = sc.nextLine();
                        out.print(name+" : "+msg);
                        out.flush();
                        msg="";
                    }
                }
            });
            sender.start();
            
            Thread receiver = new Thread(new Runnable(){
                String msg;
                @Override
                public void run(){
                    while(true){
                        try{
                            if((msg = in.readLine())!=null){
                                System.out.println("["+P+"Thiercelieux"+R+"] "+msg);
                            }
                        }catch(IOException e){
                            e.printStackTrace();
                        }
                    }
                }
            });
            receiver.start();
        }
        catch(IOException e){
            e.printStackTrace();
        }
    }

    public static void udpListener() {
        try {
            long start = System.currentTimeMillis();
            long end = start + 1 * 1000;
            byte[] receiveData = new byte[50];
            byte[] sendData = new byte[50];
    
            while (true) {  
                DatagramPacket receivePacket = new DatagramPacket(receiveData, receiveData.length);
                socket.receive(receivePacket);

                // Converting that the client received in a string (UTF-8)
                String sentence = new String(receivePacket.getData(), "UTF-8");
                // Get the IP adress of the server who sent this message
                InetAddress IPAddress = receivePacket.getAddress();

                System.out.println("["+S+IPAddress+":"+UDP_PORT+R+"]=>["+C+"Client"+R+"] '"+sentence+"'");

                // Check if it's a Werewolf server
                if (sentence.contains("I am a werewolf server")) {
                    serversList.add(IPAddress);
                    System.out.println("|_ ["+C+"Client"+R+"] Added "+S+""+IPAddress+":"+UDP_PORT+""+R+" to the servers list\n"); 
                }

                if (System.currentTimeMillis() < end) break;
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    public static void showServersList() { 
        int i = 0;
        for(InetAddress IPAddress : serversList) {
            System.out.println(" ["+C+i+R+"] "+S+IPAddress+":"+UDP_PORT+R);
            i++;
        }
    }

    public static void main(String[] args) throws IOException, InterruptedException {
        List<InetAddress> broadcastList;
        broadcastList = listAllBroadcastAddresses();

        //Broadcasting the message "Werewolf?"
        broadcast("Werewolf?", InetAddress.getByName("255.255.255.255"));
        Thread.sleep(1000);

        System.out.println("["+C+"Client"+R+"] Waiting answers from servers..\n");
        Thread.sleep(1000);
        
        udpListener();
        Thread.sleep(1000);
        System.out.println("["+C+"Client"+R+"] Found "+serversList.size()+" server(s)\n"); 
        
        Thread.sleep(1000);
        System.out.println(Y+"Werewolf server(s) available"+R);
        showServersList();

        System.out.println( Y+"\nIn order to connect to a "+S+"server"+Y+", enter his identifier ("+R+"Represented by a number between brackets"+Y+")"+R );
        Scanner scanner = new Scanner(System.in);
        int chosenServerId = scanner.nextInt();

        if (chosenServerId <= serversList.size()) {
            InetAddress IPAddress = serversList.get(chosenServerId);
            
            System.out.println("\n["+C+"Client"+R+"]=>["+S+IPAddress+":"+TCP_PORT+R+"] Connecting to the server..");
            connectTCP(IPAddress);
        } else {
            System.out.println("\n["+C+"Client"+R+"] "+F+"This identifier doesn't exist!"+R+"\n"); 
        }

    }
}