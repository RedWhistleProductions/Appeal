Appeal two-computer network check

First verify the installed Appeal Browser opens on both computers. Close it before this test.
Both computers should be on the same trusted LAN. No router port forwarding is needed.

1. Choose either computer as the server. Find its LAN IPv4 address (Linux: hostname -I; Windows: ipconfig).
2. From a terminal, run: appeal /path/to/Server.Appeal
   Windows: & "C:\Program Files\Appeal\Appeal.exe" "C:\path\Server.Appeal"
3. Confirm the Server running value is 1, followed by ECHO_READY. If it says 0, check the printed error or port conflict.
4. On the other computer, run Client.Appeal the same way. Enter the server's LAN address.
5. A successful round trip prints APPEAL_LAN_TEST before the explanatory success message.
6. Press Enter in the server terminal to stop. Swap server/client computers and repeat.

If a firewall blocks the server, allow inbound TCP 34567 only from the other computer/on the trusted private network. Do not disable the firewall. If UFW is active on Mint, a narrow temporary rule is:
  sudo ufw allow from OTHER_COMPUTER_IP to any port 34567 proto tcp
Remove it after the check:
  sudo ufw delete allow from OTHER_COMPUTER_IP to any port 34567 proto tcp
Windows may display an application firewall prompt; allow only the Private network.

This verifies TCP/ECHO in both directions. It does not certify HTTP, HTTPS, chat, file transfer, discovery, latency or untrusted Internet use. Cross-machine verification still needs both physical computers.

