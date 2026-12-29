/* mix_cells: join two eNBs and one UE on one frequency.
 *
 * The ZeroMQ radio of srsRAN connects one transmitter to one receiver. This
 * program adds the downlink samples of the two eNBs, and gives the uplink
 * samples of the UE to both. Thus the UE hears two cells on one frequency.
 * The eNB command cell_gain changes the level of a cell.
 *
 * Usage: mix_cells <eNB 1> <eNB 2> <UE> <port 1> <port 2> <port 3>
 *   eNB 1, eNB 2, UE: where they send, for example tcp://10.40.2.20:2000
 *   port 1, 2: the uplink for eNB 1 and 2, port 3: the downlink for the UE
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <zmq.h>

enum { FROM_ENB1, FROM_ENB2, FROM_UE, TO_ENB1, TO_ENB2, TO_UE, SOCKETS };
enum { CAPACITY = 1 << 20, MESSAGE = 1 << 16 }; /* numbers of floats */

typedef struct {
  float  data[CAPACITY];
  size_t size;
} fifo_t;

/* The samples for each receiver: one list per source and receiver. */
static fifo_t down[2], up[2];

static void push(fifo_t* fifo, const float* data, size_t size)
{
  if (fifo->size + size > CAPACITY) {
    fprintf(stderr, "mix_cells: a receiver is too slow\n");
    exit(1);
  }
  memcpy(fifo->data + fifo->size, data, size * sizeof(float));
  fifo->size += size;
}

static void drop(fifo_t* fifo, size_t size)
{
  fifo->size -= size;
  memmove(fifo->data, fifo->data + size, fifo->size * sizeof(float));
}

static size_t smaller(size_t a, size_t b)
{
  return a < b ? a : b;
}

int main(int argc, char** argv)
{
  if (argc != 7) {
    fprintf(stderr, "Usage: mix_cells <eNB 1> <eNB 2> <UE> <port 1> <port 2> <port 3>\n");
    return 2;
  }
  static float   buffer[CAPACITY];
  void*          context = zmq_ctx_new();
  zmq_pollitem_t items[SOCKETS];
  int            asked[SOCKETS] = {0}; /* a request waits for its answer */

  for (int i = 0; i < SOCKETS; i++) {
    void* socket = zmq_socket(context, i < TO_ENB1 ? ZMQ_REQ : ZMQ_REP);
    char  address[64];
    int   result;
    if (i < TO_ENB1) {
      result = zmq_connect(socket, argv[i + 1]);
    } else {
      snprintf(address, sizeof(address), "tcp://*:%s", argv[i + 1]);
      result = zmq_bind(socket, address);
    }
    if (result != 0) {
      fprintf(stderr, "mix_cells: %s: %s\n", argv[i + 1], zmq_strerror(zmq_errno()));
      return 1;
    }
    items[i] = (zmq_pollitem_t){socket, 0, ZMQ_POLLIN, 0};
  }
  puts("mix_cells is ready");
  fflush(stdout);

  while (1) {
    /* Ask a source for samples only when its list is short. */
    size_t waiting[] = {down[0].size, down[1].size, up[0].size > up[1].size ? up[0].size : up[1].size};
    for (int i = FROM_ENB1; i <= FROM_UE; i++) {
      if (!asked[i] && waiting[i] < MESSAGE) {
        asked[i] = zmq_send(items[i].socket, "", 1, 0) == 1;
      }
    }
    if (zmq_poll(items, SOCKETS, 100) < 0) {
      return 1;
    }
    for (int i = FROM_ENB1; i <= FROM_UE; i++) {
      if (items[i].revents & ZMQ_POLLIN) {
        int bytes = zmq_recv(items[i].socket, buffer, sizeof(buffer), 0);
        if (bytes < 0 || (size_t)bytes > sizeof(buffer)) {
          fprintf(stderr, "mix_cells: a message is not correct\n");
          return 1;
        }
        asked[i]    = 0;
        size_t size = (size_t)bytes / sizeof(float);
        if (i == FROM_UE) {
          push(&up[0], buffer, size);
          push(&up[1], buffer, size);
        } else {
          push(&down[i], buffer, size);
        }
      }
    }
    for (int i = TO_ENB1; i <= TO_UE; i++) {
      if (items[i].revents & ZMQ_POLLIN) {
        char request;
        zmq_recv(items[i].socket, &request, 1, 0);
        asked[i] = 1;
      }
    }
    for (int i = 0; i < 2; i++) {
      size_t size = smaller(up[i].size, MESSAGE);
      if (asked[TO_ENB1 + i] && size > 0) {
        zmq_send(items[TO_ENB1 + i].socket, up[i].data, size * sizeof(float), 0);
        drop(&up[i], size);
        asked[TO_ENB1 + i] = 0;
      }
    }
    size_t size = smaller(smaller(down[0].size, down[1].size), MESSAGE);
    if (asked[TO_UE] && size > 0) {
      for (size_t i = 0; i < size; i++) {
        buffer[i] = down[0].data[i] + down[1].data[i];
      }
      zmq_send(items[TO_UE].socket, buffer, size * sizeof(float), 0);
      drop(&down[0], size);
      drop(&down[1], size);
      asked[TO_UE] = 0;
    }
  }
}
