#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <time.h>
#include <unistd.h>
#include <netinet/in.h>
#include <linux/net_tstamp.h>
#include <sys/socket.h>
#include <arpa/inet.h>
#include <net/if.h>

#define PORT 5000
#define SIZE 100
#define NUM 100000
#define MULTICAST_IP "239.0.0.1"
#define MULTICAST_IF "enp6s0"  // deine Netzwerkschnittstelle anpassen

int main() {
    int sockfd;
    struct sockaddr_in servaddr;
    
    char text[SIZE + 1];

    for (int i = 0; i < SIZE; i++) {
    	text[i] = 'A';
    }
    
    text[SIZE] = '\0';

    sockfd = socket(AF_INET, SOCK_DGRAM, 0);
    if (sockfd < 0) {
        perror("socket");
        exit(EXIT_FAILURE);
    }

    // Multicast TTL (optional)
    unsigned char ttl = 1;
    if (setsockopt(sockfd, IPPROTO_IP, IP_MULTICAST_TTL, &ttl, sizeof(ttl)) < 0) {
        perror("setsockopt IP_MULTICAST_TTL");
        close(sockfd);
        exit(EXIT_FAILURE);
    }

    // Multicast Interface setzen (optional, z. B. eth0)
    struct in_addr localInterface;
    localInterface.s_addr = inet_addr("10.0.0.11");  // lokale IP der Schnittstelle
    if (setsockopt(sockfd, IPPROTO_IP, IP_MULTICAST_IF, &localInterface, sizeof(localInterface)) < 0) {
        perror("setsockopt IP_MULTICAST_IF");
        close(sockfd);
        exit(EXIT_FAILURE);
    }

    // Timestamping konfigurieren
    int timestamping_flags = SOF_TIMESTAMPING_TX_HARDWARE | SOF_TIMESTAMPING_RAW_HARDWARE;
    if (setsockopt(sockfd, SOL_SOCKET, SO_TIMESTAMPING, &timestamping_flags, sizeof(timestamping_flags)) < 0) {
        perror("setsockopt SO_TIMESTAMPING");
        close(sockfd);
        exit(EXIT_FAILURE);
    }

    // Zieladresse setzen (Multicast!)
    memset(&servaddr, 0, sizeof(servaddr));
    servaddr.sin_family = AF_INET;
    servaddr.sin_port = htons(PORT);
    servaddr.sin_addr.s_addr = inet_addr(MULTICAST_IP);

    // Logfile öffnen
    FILE *logfile = fopen("sender_log.csv", "w");
    if (!logfile) {
        perror("fopen logfile");
        close(sockfd);
        exit(EXIT_FAILURE);
    }
    fprintf(logfile, "ID,Timestamp_s,Timestamp_ns\n");

    int seq = 0;
    while (seq < NUM) {
        //char msg[100];
        char msg[SIZE + 20];
        snprintf(msg, sizeof(msg), "Packet %d , %s", seq, text);
        msg[SIZE] = '\0';

        ssize_t sent = sendto(sockfd, msg, strlen(msg), 0, (struct sockaddr *)&servaddr, sizeof(servaddr));
        if (sent < 0) {
            perror("sendto");
            break;
        }

        struct msghdr msg_hdr;
        struct iovec iov;
        char ctrl_buf[512];
        char dummy[1];
        ssize_t len;

        iov.iov_base = dummy;
        iov.iov_len = sizeof(dummy);

        msg_hdr.msg_name = NULL;
        msg_hdr.msg_namelen = 0;
        msg_hdr.msg_iov = &iov;
        msg_hdr.msg_iovlen = 1;
        msg_hdr.msg_control = ctrl_buf;
        msg_hdr.msg_controllen = sizeof(ctrl_buf);
        msg_hdr.msg_flags = 0;

        while (1) {
            len = recvmsg(sockfd, &msg_hdr, MSG_ERRQUEUE);
            if (len < 0) {
                if (errno == EAGAIN || errno == EWOULDBLOCK) {
                //    usleep(1000);
                    continue;
                }
                perror("recvmsg MSG_ERRQUEUE");
                break;
            }

            struct cmsghdr *cmsg;
            for (cmsg = CMSG_FIRSTHDR(&msg_hdr); cmsg != NULL; cmsg = CMSG_NXTHDR(&msg_hdr, cmsg)) {
                if (cmsg->cmsg_level == SOL_SOCKET && cmsg->cmsg_type == SO_TIMESTAMPING) {
                    struct timespec *ts = (struct timespec *)CMSG_DATA(cmsg);
                    fprintf(logfile, "%d,%ld,%ld\n", seq, ts[2].tv_sec, ts[2].tv_nsec);
                    fflush(logfile);
                    printf("Sent packet %d with HW timestamp %ld.%09ld\n", seq, ts[2].tv_sec, ts[2].tv_nsec);
                }
            }
            break;
        }

        seq++;
        usleep(1000);
    }

    fclose(logfile);
    close(sockfd);
    return 0;
}

