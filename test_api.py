"""
SecGPT-Lite API 测试脚本
"""
import requests
import json

API_BASE = "http://localhost:8000"

def test_health():
    """测试健康检查"""
    print("测试健康检查...")
    try:
        response = requests.get(f"{API_BASE}/")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_models():
    """测试模型列表"""
    print("\n测试模型列表...")
    try:
        response = requests.get(f"{API_BASE}/v1/models")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}")
        return False

def test_chat():
    """测试聊天接口"""
    print("\n测试聊天接口...")
    try:
        response = requests.post(
            f"{API_BASE}/v1/chat/completions",
            json={
                "model": "secgpt-lite",
                "messages": [
                    {"role": "user", "content": "什么是SQL注入？"}
                ],
                "temperature": 0.7,
                "max_tokens": 256
            }
        )
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"回答: {result['choices'][0]['message']['content'][:200]}...")
            return True
        else:
            print(f"错误: {response.text}")
            return False
    except Exception as e:
        print(f"错误: {e}")
        return False

def main():
    print("=" * 50)
    print("  SecGPT-Lite API 测试")
    print("=" * 50)
    print()

    results = {
        "健康检查": test_health(),
        "模型列表": test_models(),
        "聊天接口": test_chat(),
    }

    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    for name, result in results.items():
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {name}: {status}")

    all_passed = all(results.values())
    print(f"\n总结: {'所有测试通过!' if all_passed else '部分测试失败'}")

    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())
