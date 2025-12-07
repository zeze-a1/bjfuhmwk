import socket
import os
import hashlib


def udp_file_server(bind_ip, bind_port, save_dir="received_files"):
    # 创建 UDP 套接字并绑定地址
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((bind_ip, bind_port))
    print(f"UDP 文件服务端启动，监听 {bind_ip}:{bind_port}")

    # 确保保存目录存在
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    while True:
        print("\n等待客户端连接...")
        # 接收文件元信息
        meta_data, client_addr = server_socket.recvfrom(1024)
        file_size, file_md5, chunk_size = meta_data.decode('utf-8').split(',')
        file_size = int(file_size)
        chunk_size = int(chunk_size)
        print(f"收到文件元信息：大小 {file_size}B，MD5 {file_md5}，分片大小 {chunk_size}B")

        # 生成临时文件名（避免重名）
        temp_file = os.path.join(save_dir, "temp_file")
        with open(temp_file, 'wb') as f:
            pass  # 初始化空文件

        # 接收并重组分片
        received_chunks = {}
        expected_idx = 0
        while True:
            try:
                server_socket.settimeout(3)  # 超时表示传输结束
                chunk_data, _ = server_socket.recvfrom(chunk_size + 10)  # 预留序号长度
                # 解析分片：序号 + 数据
                idx_str, data = chunk_data.split(b'|', 1)
                chunk_idx = int(idx_str)
                received_chunks[chunk_idx] = data
                print(f"收到分片 {chunk_idx}")

                # 连续分片则写入文件
                while expected_idx in received_chunks:
                    with open(temp_file, 'ab') as f:
                        f.write(received_chunks[expected_idx])
                    del received_chunks[expected_idx]
                    expected_idx += 1
            except socket.timeout:
                break

        # 校验文件完整性
        with open(temp_file, 'rb') as f:
            recv_md5 = hashlib.md5(f.read()).hexdigest()
        if recv_md5 == file_md5:
            # 重命名为原文件（这里简化为固定名，实际可从元信息中获取）
            final_file = os.path.join(save_dir, "received_file")
            os.rename(temp_file, final_file)
            print(f"文件接收完成，已保存至 {final_file}，MD5 校验通过！")
            server_socket.sendto("文件接收成功，完整性校验通过！".encode('utf-8'), client_addr)
        else:
            print("文件接收不完整，MD5 校验失败！")
            server_socket.sendto("文件接收失败，完整性校验不通过！".encode('utf-8'), client_addr)
            os.remove(temp_file)  # 删除不完整文件


if __name__ == "__main__":
    # 示例调用：监听本地 12345 端口
    udp_file_server("0.0.0.0", 12345)