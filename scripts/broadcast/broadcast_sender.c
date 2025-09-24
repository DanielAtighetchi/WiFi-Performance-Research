#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/time.h>

#define BROADCAST_IP "10.0.0.255"
#define PORT 5001
#define BUFFER_SIZE 1470  // UDP payload size
#define DURATION 70       // Sekunden, wie lange senden

int main() {
    int sock;
    struct sockaddr_in addr;
    int broadcast = 1;
    char buffer[BUFFER_SIZE];
    memset(buffer, 'A', sizeof(buffer));

    sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        perror("socket");
        return 1;
    }

    // Broadcast erlauben
    if (setsockopt(sock, SOL_SOCKET, SO_BROADCAST, &broadcast, sizeof(broadcast)) < 0) {
        perror("setsockopt (SO_BROADCAST)");
        return 1;
    }

    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(PORT);
    inet_pton(AF_INET, BROADCAST_IP, &addr.sin_addr);

    printf("Sende UDP Broadcast auf %s:%d für %d Sekunden\n", BROADCAST_IP, PORT, DURATION);

    struct timeval start, now;
    gettimeofday(&start, NULL);

    unsigned long sent_bytes = 0;

    while (1) {
        if (sendto(sock, buffer, sizeof(buffer), 0, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
            perror("sendto");
            break;
        }
        sent_bytes += sizeof(buffer);

        gettimeofday(&now, NULL);
        double elapsed = now.tv_sec - start.tv_sec + (now.tv_usec - start.tv_usec)/1e6;
        if (elapsed >= DURATION) {
            printf("Sendezeit vorbei\n");
            break;
        }
        // Optional: Rate limit hier einbauen, falls nötig
    }

    printf("Gesendet: %lu Bytes in %.2f Sekunden (%.2f Mbps)\n",
           sent_bytes, (double)DURATION,
           (sent_bytes * 8.0) / (DURATION * 1e6));

    close(sock);
    return 0;
}

