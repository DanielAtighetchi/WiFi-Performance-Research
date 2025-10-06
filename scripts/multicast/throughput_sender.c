// multicast_sender_max.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <time.h>

#define MULTICAST_GROUP "239.0.0.1"
#define MULTICAST_PORT 5001
#define PACKET_SIZE 1400
#define DURATION_SEC 70

int main() {
    int sock;
    struct sockaddr_in addr;
    char data[PACKET_SIZE];
    memset(data, 'A', sizeof(data));

    // Create UDP socket
    sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        perror("socket");
        exit(1);
    }

    // Set TTL (important for multicast scope)
    int ttl = 1;
    setsockopt(sock, IPPROTO_IP, IP_MULTICAST_TTL, &ttl, sizeof(ttl));
    
    // Multicast Interface setzen (optional, z. B. eth0)
    struct in_addr localInterface;
    localInterface.s_addr = inet_addr("10.0.0.11");  // lokale IP der Schnittstelle
    if (setsockopt(sock, IPPROTO_IP, IP_MULTICAST_IF, &localInterface, sizeof(localInterface)) < 0) {
        perror("setsockopt IP_MULTICAST_IF");
        close(sock);
        exit(EXIT_FAILURE);
    }

    // Set destination
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(MULTICAST_PORT);
    inet_pton(AF_INET, MULTICAST_GROUP, &addr.sin_addr);

    // Timing
    struct timespec start, now;
    clock_gettime(CLOCK_MONOTONIC, &start);
    
    size_t total_sent = 0;

    while (1) {
        clock_gettime(CLOCK_MONOTONIC, &now);
        double elapsed = (now.tv_sec - start.tv_sec) + 
                         (now.tv_nsec - start.tv_nsec) / 1e9;
        if (elapsed >= DURATION_SEC) break;

        ssize_t sent = sendto(sock, data, sizeof(data), 0,
                              (struct sockaddr*)&addr, sizeof(addr));
        if (sent < 0) {
            perror("sendto");
            break;
        }
        total_sent += sent;
    }

    printf("Sent %.2f MB in %d seconds\n", total_sent / (1000.0 * 1000.0), DURATION_SEC);
    printf("Average rate: %.2f Mbps\n", (total_sent * 8.0) / (1e6 * DURATION_SEC));

    close(sock);
    return 0;
}

