#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/time.h>
#include <pthread.h>
#include <time.h>

#define DEFAULT_TARGET_IP "10.0.0.2"
#define PORT 5001
#define BUFFER_SIZE 1470
#define DURATION 12
#define MAX_STREAMS 16

struct stream_data {
    int stream_id;
    char target_ip[16];
    int target_rate_mbps;
    unsigned long bytes_sent;
    unsigned long packets_sent;
    int running;
    FILE* log_file;
    pthread_mutex_t* stats_mutex;
};

struct global_stats {
    unsigned long total_bytes;
    unsigned long total_packets;
    struct timeval start_time;
    FILE* summary_log;
    pthread_mutex_t mutex;
     int current_interval;
};

struct global_stats g_stats = {0};

void* sender_thread(void* arg) {
    struct stream_data* data = (struct stream_data*)arg;
    int sock;
    struct sockaddr_in addr;
    char buffer[BUFFER_SIZE];
    memset(buffer, 'A' + data->stream_id, sizeof(buffer));

    sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        perror("socket");
        return NULL;
    }

    // Increase socket buffer
    int sndbuf = 262144; // 256KB
    setsockopt(sock, SOL_SOCKET, SO_SNDBUF, &sndbuf, sizeof(sndbuf));

    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(PORT + data->stream_id);
    inet_pton(AF_INET, data->target_ip, &addr.sin_addr);

    struct timeval start, now, last_report;
    gettimeofday(&start, NULL);
    last_report = start;

    unsigned long bytes_this_second = 0;
    unsigned long packets_this_second = 0;
    
    printf("Stream %d: Target rate %d Mbps (max speed) to %s:%d\n", 
           data->stream_id, data->target_rate_mbps, 
           data->target_ip, PORT + data->stream_id);

    data->running = 1;
    data->bytes_sent = 0;
    data->packets_sent = 0;

    while (data->running) {
        if (sendto(sock, buffer, sizeof(buffer), 0, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
            perror("sendto");
            break;
        }
        
        data->bytes_sent += sizeof(buffer);
        data->packets_sent++;
        bytes_this_second += sizeof(buffer);
        packets_this_second++;

        // Update global stats
        pthread_mutex_lock(data->stats_mutex);
        g_stats.total_bytes += sizeof(buffer);
        g_stats.total_packets++;
        pthread_mutex_unlock(data->stats_mutex);

        gettimeofday(&now, NULL);
        double total_elapsed = now.tv_sec - start.tv_sec + (now.tv_usec - start.tv_usec)/1e6;
        double since_last = now.tv_sec - last_report.tv_sec + (now.tv_usec - last_report.tv_usec)/1e6;

        // Report every second
        if (since_last >= 1.0) {
            double mbps = (bytes_this_second * 8.0) / 1e6;
            
            printf("[Stream %d] [%.0f sec] %.2f Mbps (%lu packets)\n", 
                   data->stream_id, total_elapsed, mbps, packets_this_second);
            
            // Log to unified file with interval formatting
            pthread_mutex_lock(data->stats_mutex);
            fprintf(g_stats.summary_log, "Interval %.0f | Stream %d: %.2f Mbps, %lu packets, %lu bytes\n", 
                    total_elapsed, data->stream_id, mbps, packets_this_second, bytes_this_second);
            fflush(g_stats.summary_log);
            pthread_mutex_unlock(data->stats_mutex);
            
            bytes_this_second = 0;
            packets_this_second = 0;
            last_report = now;
        }

        if (total_elapsed >= DURATION) {
            data->running = 0;
            break;
        }

        // No rate limiting - send at maximum speed
    }

    close(sock);
    return NULL;
}

void print_summary() {
    struct timeval now;
    gettimeofday(&now, NULL);
    double total_time = now.tv_sec - g_stats.start_time.tv_sec + 
                       (now.tv_usec - g_stats.start_time.tv_usec)/1e6;
    
    double total_mbps = (g_stats.total_bytes * 8.0) / (total_time * 1e6);
    
    printf("\n=== SENDER SUMMARY ===\n");
    printf("Total sent: %lu bytes (%lu packets) in %.2f seconds\n", 
           g_stats.total_bytes, g_stats.total_packets, total_time);
    printf("Average rate: %.2f Mbps\n", total_mbps);
    
    // Write summary to log
    fprintf(g_stats.summary_log, "\n=== SENDER SUMMARY ===\n");
    fprintf(g_stats.summary_log, "Total sent: %lu bytes (%lu packets) in %.2f seconds\n", 
            g_stats.total_bytes, g_stats.total_packets, total_time);
    fprintf(g_stats.summary_log, "Average rate: %.2f Mbps\n", total_mbps);
    fflush(g_stats.summary_log);
}

int main(int argc, char* argv[]) {
    int num_streams = 1;
    int total_rate_mbps = 950;
    char target_ip[16];
    strcpy(target_ip, DEFAULT_TARGET_IP);

    // Parse command line arguments
    if (argc > 1) {
        num_streams = atoi(argv[1]);
        if (num_streams > MAX_STREAMS) num_streams = MAX_STREAMS;
        if (num_streams < 1) num_streams = 1;
    }
    if (argc > 2) {
        total_rate_mbps = atoi(argv[2]);
        if (total_rate_mbps < 1) total_rate_mbps = 1;
    }
    if (argc > 3) {
        strncpy(target_ip, argv[3], sizeof(target_ip) - 1);
        target_ip[sizeof(target_ip) - 1] = '\0';
    }

    int rate_per_stream_mbps = total_rate_mbps / num_streams;
    int remainder_mbps = total_rate_mbps % num_streams;

    printf("UDP Unicast Sender\n");
    printf("Target: %s, Streams: %d, Total Rate: %d Mbps (%.1f Mbps per stream)\n", 
           target_ip, num_streams, total_rate_mbps, (float)total_rate_mbps / num_streams);
    printf("Duration: %d seconds\n\n", DURATION);

    // Initialize global stats
    pthread_mutex_init(&g_stats.mutex, NULL);
    gettimeofday(&g_stats.start_time, NULL);
    g_stats.summary_log = fopen("sender_log.txt", "w");
    if (!g_stats.summary_log) {
        perror("Failed to create log file");
        return 1;
    }

    // Write header to log file
    fprintf(g_stats.summary_log, "=== UDP UNICAST SENDER LOG ===\n");
    fprintf(g_stats.summary_log, "Target: %s, Streams: %d, Total Rate: %d Mbps\n\n", 
            target_ip, num_streams, total_rate_mbps);
    fflush(g_stats.summary_log);

    pthread_t threads[MAX_STREAMS];
    struct stream_data streams[MAX_STREAMS];

    // Create and start threads
    for (int i = 0; i < num_streams; i++) {
        streams[i].stream_id = i;
        strcpy(streams[i].target_ip, target_ip);
        streams[i].target_rate_mbps = rate_per_stream_mbps + (i < remainder_mbps ? 1 : 0);
        streams[i].log_file = NULL; // No longer used
        streams[i].stats_mutex = &g_stats.mutex;
        streams[i].running = 1;

        pthread_create(&threads[i], NULL, sender_thread, &streams[i]);
    }

    // Wait for all threads
    for (int i = 0; i < num_streams; i++) {
        pthread_join(threads[i], NULL);
    }

    print_summary();

    // Cleanup
    for (int i = 0; i < num_streams; i++) {
        printf("Stream %d final: %lu bytes, %lu packets\n", 
               i, streams[i].bytes_sent, streams[i].packets_sent);
    }

    fclose(g_stats.summary_log);
    pthread_mutex_destroy(&g_stats.mutex);

    return 0;
}
