#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <time.h>

#define MULTICAST_GROUP "239.0.0.1"
#define MULTICAST_PORT 5001
#define BUFFER_SIZE 2048
#define DURATION_SEC 60

int main() {
    int sock;
    struct sockaddr_in addr;
    struct ip_mreq mreq;
    char buffer[BUFFER_SIZE];

    sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        perror("socket");
        exit(1);
    }

    int reuse = 1;
    setsockopt(sock, SOL_SOCKET, SO_REUSEADDR, &reuse, sizeof(reuse));

    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(MULTICAST_PORT);
    addr.sin_addr.s_addr = htonl(INADDR_ANY);

    if (bind(sock, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("bind");
        exit(1);
    }

    mreq.imr_multiaddr.s_addr = inet_addr(MULTICAST_GROUP);
    mreq.imr_interface.s_addr = inet_addr("10.0.0.12");
    if (setsockopt(sock, IPPROTO_IP, IP_ADD_MEMBERSHIP, &mreq, sizeof(mreq)) < 0) {
        perror("setsockopt");
        exit(1);
    }

    struct timespec start, now, last_report;
    int start_initialized = 0;
    size_t total_received = 0;
    size_t received_this_second = 0;

    while (1) {
        ssize_t len = recv(sock, buffer, sizeof(buffer), MSG_DONTWAIT);
        if (len > 0) {
            total_received += len;
            received_this_second += len;
        } else {
            continue;
        }
        if (!start_initialized) {
            clock_gettime(CLOCK_MONOTONIC, &start);
            last_report = start;
            start_initialized = 1;
        }

        clock_gettime(CLOCK_MONOTONIC, &now);
        double total_elapsed = (now.tv_sec - start.tv_sec) + 
                               (now.tv_nsec - start.tv_nsec) / 1e9;
        double since_last = (now.tv_sec - last_report.tv_sec) + 
                            (now.tv_nsec - last_report.tv_nsec) / 1e9;

        if (since_last >= 1.0 && start_initialized) {
            double mbps = (received_this_second * 8.0) / 1e6;
            printf("[%.0f sec] Current rate: %.2f Mbps\n", total_elapsed, mbps);
            received_this_second = 0;
            last_report = now;
        }

        if (total_elapsed >= DURATION_SEC)
            break;
    }

    printf("\nTotal received: %.2f MB in %d seconds\n", total_received / (1000.0 * 1000.0), DURATION_SEC);
    printf("Average rate: %.2f Mbps\n", (total_received * 8.0) / (1e6 * DURATION_SEC));

    close(sock);
    return 0;
}

