"""
演示脚本 - 展示分层多智能体系统的功能
"""

import asyncio
from main import InteractiveAgentSystem


async def demo():
    """演示系统功能"""
    
    print("\n" + "="*60)
    print("开始演示分层多智能体系统")
    print("="*60 + "\n")
    
    system = InteractiveAgentSystem()
    
    # 测试用例 1: AI 智能客服系统
    test_case_1 = "我需要开发一个简单的图书管理系统，包括用户登录、图书查询、借还书功能，请用 Python Flask 实现"
    
    print(f"\n{'='*60}")
    print(f"测试案例 1: {test_case_1}")
    print(f"{'='*60}\n")
    
    result = await system.process_request(test_case_1)
    system.display_report(result)
    
    print("\n\n" + "="*60)
    print("演示完成！")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(demo())
