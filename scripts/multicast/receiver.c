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

#define PORT 5000
#define MULTICAST_IP "239.0.0.1"  // Muss mit Sender übereinstimmen

int main() {
    int sockfd;
    struct sockaddr_in addr;

    sockfd = socket(AF_INET, SOCK_DGRAM, 0);
    if (sockfd < 0) {
        perror("socket");
        exit(EXIT_FAILURE);
    }

    // Multicast-Gruppenbeitritt vorbereiten
    struct ip_mreq mreq;
    mreq.imr_multiaddr.s_addr = inet_addr(MULTICAST_IP);
    //mreq.imr_interface.s_addr = htonl(INADDR_ANY);  // Empfange auf allen Interfaces
    mreq.imr_interface.s_addr = inet_addr("10.0.0.12");  // Deine lokale IP


    if (setsockopt(sockfd, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mreq, sizeof(mreq)) < 0) {
        perror("setsockopt IP_ADD_MEMBERSHIP");
        close(sockfd);
        exit(EXIT_FAILURE);
    }

    // Timestamping aktivieren
    int timestamping_flags = SOF_TIMESTAMPING_RX_HARDWARE | SOF_TIMESTAMPING_RAW_HARDWARE;
    if (setsockopt(sockfd, SOL_SOCKET, SO_TIMESTAMPING, &timestamping_flags, sizeof(timestamping_flags)) < 0) {
        perror("setsockopt SO_TIMESTAMPING");
        close(sockfd);
        exit(EXIT_FAILURE);
    }

    // Binde an lokale Adresse/Port
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(PORT);
    addr.sin_addr.s_addr = htonl(INADDR_ANY);  // Empfange von allen

    if (bind(sockfd, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        perror("bind");
        close(sockfd);
        exit(EXIT_FAILURE);
    }

    FILE *logfile = fopen("receiver_log.csv", "w");
    if (!logfile) {
        perror("fopen logfile");
        close(sockfd);
        exit(EXIT_FAILURE);
    }
    fprintf(logfile, "ID,Timestamp_s,Timestamp_ns\n");

    while (1) {
        char buffer[2048];
        char ctrl_buf[512];
        struct iovec iov = { buffer, sizeof(buffer) };
        struct msghdr msg = {
            .msg_name = NULL,
            .msg_namelen = 0,
            .msg_iov = &iov,
            .msg_iovlen = 1,
            .msg_control = ctrl_buf,
            .msg_controllen = sizeof(ctrl_buf),
            .msg_flags = 0
        };

        ssize_t len = recvmsg(sockfd, &msg, 0);
        if (len < 0) {
            perror("recvmsg");
            continue;
        }

        buffer[len] = '\0';
        printf("Received: %s\n", buffer);

        struct cmsghdr *cmsg;
        char *ID;
        for (cmsg = CMSG_FIRSTHDR(&msg); cmsg != NULL; cmsg = CMSG_NXTHDR(&msg, cmsg)) {
            if (cmsg->cmsg_level == SOL_SOCKET && cmsg->cmsg_type == SO_TIMESTAMPING) {
                struct timespec *ts = (struct timespec *)CMSG_DATA(cmsg);
                ID = strtok(buffer, " ");
                ID = strtok(NULL, " ");
                fprintf(logfile, "%s,%ld,%ld\n", ID, ts[2].tv_sec, ts[2].tv_nsec);
                fflush(logfile);
                printf("HW Timestamp: %ld.%09ld\n", ts[2].tv_sec, ts[2].tv_nsec);
            }
        }
    }

    fclose(logfile);
    close(sockfd);
    return 0;
}

