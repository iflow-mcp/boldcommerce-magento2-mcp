#!/usr/bin/env python3
import asyncio
import json
import sys
import os

async def test_mcp_server():
    """测试MCP服务器的list_tools功能"""
    # 设置环境变量
    env = os.environ.copy()
    env['MAGENTO_API_TOKEN'] = 'test_token'
    env['MAGENTO_BASE_URL'] = 'https://test.example.com/rest/V1'
    
    # 启动MCP服务器
    process = await asyncio.create_subprocess_exec(
        'node', 'mcp-server.js',
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env,
        cwd='/app/auto-mcp-upload/data/5585'
    )
    
    # 等待服务器启动
    await asyncio.sleep(2)
    
    # 发送初始化请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }
    
    request_json = json.dumps(init_request) + '\n'
    process.stdin.write(request_json.encode())
    await process.stdin.drain()
    
    # 读取初始化响应
    response_line = await asyncio.wait_for(process.stdout.readline(), timeout=5)
    init_response = json.loads(response_line.decode())
    print(f"初始化响应: {json.dumps(init_response, indent=2)}")
    
    # 发送initialized通知
    initialized_notification = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    
    notification_json = json.dumps(initialized_notification) + '\n'
    process.stdin.write(notification_json.encode())
    await process.stdin.drain()
    
    # 发送list_tools请求
    list_tools_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    
    request_json = json.dumps(list_tools_request) + '\n'
    process.stdin.write(request_json.encode())
    await process.stdin.drain()
    
    # 读取list_tools响应
    response_line = await asyncio.wait_for(process.stdout.readline(), timeout=5)
    list_tools_response = json.loads(response_line.decode())
    print(f"\n工具列表响应: {json.dumps(list_tools_response, indent=2)}")
    
    # 提取工具数量
    if 'result' in list_tools_response and 'tools' in list_tools_response['result']:
        tools = list_tools_response['result']['tools']
        print(f"\n✅ 测试成功！找到 {len(tools)} 个工具")
        for tool in tools:
            print(f"  - {tool.get('name')}: {tool.get('description')}")
        return True
    else:
        print(f"\n❌ 测试失败：无法获取工具列表")
        return False
    
    # 关闭进程
    process.terminate()
    await process.wait()

if __name__ == '__main__':
    try:
        success = asyncio.run(test_mcp_server())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)