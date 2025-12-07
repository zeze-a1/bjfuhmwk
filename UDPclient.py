import socket
import os
import hashlib


def create_test_file(file_path, size_bytes):
    """自动生成指定大小的测试文件（填充随机数据）"""
    with open(file_path, 'wb') as f:
        # 写入指定字节数的随机数据（若需快速生成，可用 b'0'*size_bytes 替代）
        f.write(os.urandom(size_bytes))
    print(f"已自动生成 {size_bytes} 字节的测试文件：{file_path}")
    return file_path


def udp_file_client(server_ip, server_port, file_size, temp_file="temp_test_file", chunk_size=1024):
    # 1. 自动生成指定大小的临时文件
    file_path = create_test_file(temp_file, file_size)

    # 2. 创建 UDP 套接字并发送文件（逻辑同之前的客户端）
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_addr = (server_ip, server_port)

    # 读取文件元信息（大小、MD5）
    with open(file_path, 'rb') as f:
        file_md5 = hashlib.md5(f.read()).hexdigest()
        f.seek(0)

    # 发送元信息（大小、MD5、分片大小）
    meta_data = f"{file_size},{file_md5},{chunk_size}".encode('utf-8')
    client_socket.sendto(meta_data, server_addr)

    # 分片发送文件内容
    chunk_idx = 0
    total_chunks = (file_size + chunk_size - 1) // chunk_size  # 总分片数
    with open(file_path, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            chunk_data = f"{chunk_idx}|".encode('utf-8') + chunk
            client_socket.sendto(chunk_data, server_addr)
            chunk_idx += 1
            print(f"已发送分片 {chunk_idx}/{total_chunks}", end='\r')
    print("\n文件发送完成")

    # 接收服务端确认
    client_socket.settimeout(5)
    try:
        response, _ = client_socket.recvfrom(1024)
        print(f"服务端反馈：{response.decode('utf-8')}")
    except socket.timeout:
        print("未收到服务端确认")

    # 清理临时文件（可选）
    os.remove(file_path)
    print("临时文件已删除")
    client_socket.close()


if __name__ == "__main__":
    # 示例：自动生成 500KB 的文件并发送到本地服务端
    udp_file_client(
        server_ip="127.0.0.1",
        server_port=12345,
        file_size=1024* 1024,  # 文件大小：500KB（可自定义，如 1024 为 1KB，1024*1024 为 1MB）
        chunk_size=1024  # 分片大小：1KB
    )