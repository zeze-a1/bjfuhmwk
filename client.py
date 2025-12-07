import socket
import argparse
import time


def send_file(server_ip, server_port, file_path):
    """发送文件到服务器"""
    # 主socket变量
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_address = (server_ip, server_port)

    try:
        # 发送文件名
        file_name = file_path.split('/')[-1] if '/' in file_path else file_path.split('\\')[-1]
        udp_socket.sendto(f"FILE:{file_name}".encode(), server_address)
        print(f"📤 发送文件名: {file_name}")

        # 读取文件内容
        with open(file_path, 'rb') as file_handle:  # 使用 file_handle 而不是 sock
            content = file_handle.read()

        # 分块发送（模拟大文件传输）
        chunk_size = 512
        for i in range(0, len(content), chunk_size):
            chunk = content[i:i + chunk_size]
            udp_socket.sendto(chunk, server_address)
            print(f"  发送数据块 {i // chunk_size + 1}...")
            time.sleep(0.1)  # 模拟网络延迟

        # 发送结束标记
        udp_socket.sendto(b"END", server_address)
        print("✅ 文件发送完成")

        # 等待服务器确认
        udp_socket.settimeout(5)
        response, _ = udp_socket.recvfrom(1024)
        print(f"服务器确认: {response.decode()}")

    except FileNotFoundError:
        print(f"❌ 文件不存在: {file_path}")
    except socket.timeout:
        print("⚠️ 服务器响应超时")
    except Exception as e:
        print(f"❌ 发送错误: {e}")
    finally:
        udp_socket.close()


def simple_test(server_ip, server_port, message):
    """简单的测试函数"""
    # 使用不同的变量名避免冲突
    test_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    test_socket.sendto(message.encode(), (server_ip, server_port))
    print(f"📤 发送测试消息: {message}")

    # 尝试接收回复
    test_socket.settimeout(2)
    try:
        response, _ = test_socket.recvfrom(1024)
        print(f"服务器回复: {response.decode()}")
    except socket.timeout:
        print("⚠️ 未收到服务器回复")

    test_socket.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP文件传输客户端")
    parser.add_argument("--server", type=str, default="127.0.0.1", help="服务器IP地址")
    parser.add_argument("--port", type=int, default=12345, help="服务器端口")
    parser.add_argument("--file", type=str, help="要发送的文件路径")
    parser.add_argument("--msg", type=str, default="Hello Server!", help="发送测试消息")

    args = parser.parse_args()

    # 如果没有指定文件，发送测试消息
    if args.file:
        send_file(args.server, args.port, args.file)
    else:
        simple_test(args.server, args.port, args.msg)