#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/time.h>
#include <pthread.h>
#include <time.h>

#define PORT 5001
#define BUFFER_SIZE 2048
#define DURATION 10
#define MAX_STREAMS 16

struct stream_data {
    int stream_id;
    int port;
    unsigned long bytes_received;
    unsigned long packets_received;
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
    int streams_active;
    int current_interval;
    int global_timer_started;
    struct timeval last_global_report;
};

struct global_stats g_stats = {0};

void* receiver_thread(void* arg) {
    struct stream_data* data = (struct stream_data*)arg;
    int sock;
    struct sockaddr_in addr, sender_addr;
    socklen_t sender_len = sizeof(sender_addr);
    char buffer[BUFFER_SIZE];

    sock = socket(AF_INET, SOCK_DGRAM, 0);
    if (sock < 0) {
        perror("socket");
        return NULL;
    }

    // Increase socket buffer
    int rcvbuf = 262144; // 256KB
    setsockopt(sock, SOL_SOCKET, SO_RCVBUF, &rcvbuf, sizeof(rcvbuf));

    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons(data->port);
    addr.sin_addr.s_addr = htonl(INADDR_ANY);

    if (bind(sock, (struct sockaddr*)&addr, sizeof(addr)) < 0) {
        perror("bind");
        return NULL;
    }

    printf("Stream %d: Listening on port %d\n", data->stream_id, data->port);

    struct timeval start, now, last_report;
    int start_initialized = 0;
    unsigned long bytes_this_second = 0;
    unsigned long packets_this_second = 0;

    data->running = 1;
    data->bytes_received = 0;
    data->packets_received = 0;

    while (data->running) {
        ssize_t len = recvfrom(sock, buffer, sizeof(buffer), MSG_DONTWAIT, 
                               (struct sockaddr*)&sender_addr, &sender_len);
        if (len > 0) {
            if (!start_initialized) {
                gettimeofday(&start, NULL);
                last_report = start;
                start_initialized = 1;
            }

            // Start global timer on first packet received by any stream
            pthread_mutex_lock(data->stats_mutex);
            if (!g_stats.global_timer_started) {
                gettimeofday(&g_stats.start_time, NULL);
                g_stats.last_global_report = g_stats.start_time;
                g_stats.global_timer_started = 1;
                printf("First packet received - starting timer\n");
            }
            pthread_mutex_unlock(data->stats_mutex);

            data->bytes_received += len;
            data->packets_received++;
            bytes_this_second += len;
            packets_this_second++;

            // Update global stats
            pthread_mutex_lock(data->stats_mutex);
            g_stats.total_bytes += len;
            g_stats.total_packets++;
            
            // Print global total every 5 seconds
            struct timeval current_time;
            gettimeofday(&current_time, NULL);
            double since_global_report = current_time.tv_sec - g_stats.last_global_report.tv_sec + 
                                       (current_time.tv_usec - g_stats.last_global_report.tv_usec)/1e6;
            
            if (since_global_report >= 1.0) {
                double global_elapsed = current_time.tv_sec - g_stats.start_time.tv_sec + 
                                      (current_time.tv_usec - g_stats.start_time.tv_usec)/1e6;
                double current_global_mbps = (g_stats.total_bytes * 8.0) / (global_elapsed * 1e6);
                
                printf(">>> [%.0f sec] GLOBAL TOTAL: %.2f MB (%.2f Mbps average) <<<\n", 
                       global_elapsed, g_stats.total_bytes / 1000000.0, current_global_mbps);
                
                g_stats.last_global_report = current_time;
            }
            
            pthread_mutex_unlock(data->stats_mutex);

            gettimeofday(&now, NULL);
            double total_elapsed = now.tv_sec - start.tv_sec + (now.tv_usec - start.tv_usec)/1e6;
            double since_last = now.tv_sec - last_report.tv_sec + (now.tv_usec - last_report.tv_usec)/1e6;

            // Report every second
            if (since_last >= 1.0 && start_initialized) {
                double mbps = (bytes_this_second * 8.0) / 1e6;
                
                printf("[Stream %d] [%.0f sec] %.2f Mbps (%lu packets) [Total: %lu bytes]\n", 
                       data->stream_id, total_elapsed, mbps, packets_this_second, data->bytes_received);
                
                // Log to unified file with interval formatting
                pthread_mutex_lock(data->stats_mutex);
                fprintf(g_stats.summary_log, "Interval %.0f | Stream %d: %.2f Mbps, %lu packets, %lu bytes [Total: %lu bytes]\n", 
                        total_elapsed, data->stream_id, mbps, packets_this_second, bytes_this_second, data->bytes_received);
                
                // Also log global total for this interval
                fprintf(g_stats.summary_log, "Interval %.0f | Global Total: %lu bytes (%.2f MB)\n", 
                        total_elapsed, g_stats.total_bytes, g_stats.total_bytes / 1000000.0);
                
                fflush(g_stats.summary_log);
                pthread_mutex_unlock(data->stats_mutex);
                
                bytes_this_second = 0;
                packets_this_second = 0;
                last_report = now;
            }

            if (start_initialized && total_elapsed >= DURATION) {
                data->running = 0;
                break;
            }
        } else {
            // No data received, small sleep to prevent busy waiting
            usleep(1000); // 1ms
            
            // Check if we should stop even if no data received
            if (start_initialized) {
                gettimeofday(&now, NULL);
                double total_elapsed = now.tv_sec - start.tv_sec + (now.tv_usec - start.tv_usec)/1e6;
                if (total_elapsed >= DURATION) {
                    data->running = 0;
                    break;
                }
            }
        }
    }

    close(sock);
    return NULL;
}

void print_summary() {
    struct timeval now;
    gettimeofday(&now, NULL);
    
    double total_time = 0;
    double total_mbps = 0;
    
    if (g_stats.global_timer_started) {
        total_time = now.tv_sec - g_stats.start_time.tv_sec + 
                     (now.tv_usec - g_stats.start_time.tv_usec)/1e6;
        total_mbps = g_stats.total_bytes > 0 ? (g_stats.total_bytes * 8.0) / (total_time * 1e6) : 0;
    } else {
        printf("No packets received - cannot calculate statistics\n");
    }
    
    printf("\n=== RECEIVER SUMMARY ===\n");
    if (g_stats.global_timer_started) {
        printf("Total received: %lu bytes (%lu packets) in %.2f seconds\n", 
               g_stats.total_bytes, g_stats.total_packets, total_time);
        printf("Average rate: %.2f Mbps\n", total_mbps);
        
        // Write summary to log
        fprintf(g_stats.summary_log, "\n=== RECEIVER SUMMARY ===\n");
        fprintf(g_stats.summary_log, "Total received: %lu bytes (%lu packets) in %.2f seconds\n", 
                g_stats.total_bytes, g_stats.total_packets, total_time);
        fprintf(g_stats.summary_log, "Average rate: %.2f Mbps\n", total_mbps);
    } else {
        printf("No packets received\n");
        fprintf(g_stats.summary_log, "\n=== RECEIVER SUMMARY ===\n");
        fprintf(g_stats.summary_log, "No packets received\n");
    }
    fflush(g_stats.summary_log);
}

int main(int argc, char* argv[]) {
    int num_streams = 1;

    // Parse command line arguments
    if (argc > 1) {
        num_streams = atoi(argv[1]);
        if (num_streams > MAX_STREAMS) num_streams = MAX_STREAMS;
        if (num_streams < 1) num_streams = 1;
    }

    printf("UDP Unicast Receiver\n");
    printf("Streams: %d, Duration: %d seconds\n", num_streams, DURATION);
    printf("Listening on ports %d-%d\n\n", PORT, PORT + num_streams - 1);

    // Initialize global stats
    pthread_mutex_init(&g_stats.mutex, NULL);
    // Don't start global timer yet - wait for first packet
    g_stats.summary_log = fopen("receiver_log.txt", "w");
    if (!g_stats.summary_log) {
        perror("Failed to create log file");
        return 1;
    }

    // Write header to log file
    fprintf(g_stats.summary_log, "=== UDP UNICAST RECEIVER LOG ===\n");
    fprintf(g_stats.summary_log, "Streams: %d, Duration: %d seconds\n");
    fprintf(g_stats.summary_log, "Listening on ports %d-%d\n\n", PORT, PORT + num_streams - 1);
    fflush(g_stats.summary_log);

    pthread_t threads[MAX_STREAMS];
    struct stream_data streams[MAX_STREAMS];

    // Create and start threads
    for (int i = 0; i < num_streams; i++) {
        streams[i].stream_id = i;
        streams[i].port = PORT + i;
        streams[i].log_file = NULL; // No longer used
        streams[i].stats_mutex = &g_stats.mutex;
        streams[i].running = 1;

        pthread_create(&threads[i], NULL, receiver_thread, &streams[i]);
    }

    // Wait for all threads
    for (int i = 0; i < num_streams; i++) {
        pthread_join(threads[i], NULL);
    }

    print_summary();

    // Cleanup
    for (int i = 0; i < num_streams; i++) {
        printf("Stream %d final: %lu bytes, %lu packets\n", 
               i, streams[i].bytes_received, streams[i].packets_received);
    }

    fclose(g_stats.summary_log);
    pthread_mutex_destroy(&g_stats.mutex);

    return 0;
}
