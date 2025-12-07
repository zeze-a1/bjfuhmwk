import argparse
import socket


def start_server(port=12345):
    """启动UDP服务器"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('0.0.0.0', port))
    print(f"🎯 UDP服务器已启动，监听端口: {port}")
    print("等待客户端连接...")

    try:
        while True:
            data, addr = sock.recvfrom(1024)
            print(f"\n📨 来自 {addr} 的消息: {data.decode()}")
            # 简单回复确认
            sock.sendto(f"已收到 {len(data)} 字节".encode(), addr)
    except KeyboardInterrupt:
        print("\n🛑 服务器已停止")
    finally:
        sock.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP文件传输服务器")
    parser.add_argument("--port", type=int, default=12345, help="服务器端口")
    args = parser.parse_args()
    start_server(args.port)