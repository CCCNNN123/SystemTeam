#!/usr/bin/env python3
"""
任务执行脚本 - 演示如何以编程方式调用分层多智能体系统

使用示例:
    python execute_task.py "创建一个待办事项应用"
    python execute_task.py --input "设计一个电商网站" --output report.md
"""

import asyncio
import argparse
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from main import InteractiveAgentSystem


async def execute_task(user_input: str, output_file: str = None):
    """
    执行单个任务并可选保存结果
    
    Args:
        user_input: 用户输入的任务描述
        output_file: 输出文件路径（可选）
    """
    print(f"\n{'='*60}")
    print(f"开始执行任务: {user_input}")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # 创建系统实例
    system = InteractiveAgentSystem()
    
    # 处理请求
    result = await system.process_request(user_input)
    
    # 获取最终报告
    final_report = result.get("final_report", "报告生成失败")
    
    # 显示报告
    print("\n" + "="*60)
    print("最终项目方案报告")
    print("="*60)
    print(final_report)
    print("\n" + "="*60)
    
    # 如果指定了输出文件，保存报告
    if output_file:
        try:
            # 确保目录存在
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # 写入文件
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# 项目方案报告\n\n")
                f.write(f"**任务**: {user_input}\n\n")
                f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"---\n\n")
                f.write(final_report)
            
            print(f"\n✓ 报告已保存到: {output_file}")
        except Exception as e:
            print(f"\n✗ 保存报告失败: {str(e)}")
    
    return result


def batch_execute_tasks(task_list: list, output_dir: str = "outputs"):
    """
    批量执行多个任务
    
    Args:
        task_list: 任务描述列表
        output_dir: 输出目录
    """
    print(f"\n{'='*60}")
    print(f"批量执行 {len(task_list)} 个任务")
    print(f"输出目录: {output_dir}")
    print(f"{'='*60}\n")
    
    # 确保输出目录存在
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    results = []
    
    for i, task in enumerate(task_list, 1):
        print(f"\n[{i}/{len(task_list)}] 执行任务: {task[:50]}...")
        
        # 生成输出文件名
        safe_name = "".join(c for c in task[:30] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')
        output_file = os.path.join(output_dir, f"{safe_name}.md")
        
        # 执行任务
        result = asyncio.run(execute_task(task, output_file))
        results.append({
            "task": task,
            "result": result,
            "output_file": output_file
        })
        
        print(f"✓ 任务 {i} 完成\n")
    
    # 生成汇总报告
    summary_file = os.path.join(output_dir, "batch_summary.md")
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("# 批量任务执行汇总\n\n")
        f.write(f"**执行时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**任务数量**: {len(task_list)}\n\n")
        f.write("---\n\n")
        
        for i, item in enumerate(results, 1):
            f.write(f"## 任务 {i}: {item['task']}\n\n")
            f.write(f"**输出文件**: [{item['output_file']}]({item['output_file']})\n\n")
            f.write("---\n\n")
    
    print(f"\n{'='*60}")
    print(f"批量执行完成！")
    print(f"汇总报告: {summary_file}")
    print(f"{'='*60}\n")
    
    return results


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="分层多智能体系统 - 任务执行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 执行单个任务
  python execute_task.py "创建一个博客系统"
  
  # 执行任务并保存报告
  python execute_task.py "设计一个在线商城" --output report.md
  
  # 批量执行任务
  python execute_task.py --batch "任务1" "任务2" "任务3" --output-dir results
        """
    )
    
    parser.add_argument(
        'input',
        nargs='?',
        help='任务描述（如果不使用 --batch）'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='输出文件路径（仅用于单任务模式）'
    )
    
    parser.add_argument(
        '--batch', '-b',
        nargs='+',
        help='批量执行多个任务'
    )
    
    parser.add_argument(
        '--output-dir', '-d',
        default='outputs',
        help='批量执行的输出目录（默认: outputs）'
    )
    
    args = parser.parse_args()
    
    # 批量模式
    if args.batch:
        batch_execute_tasks(args.batch, args.output_dir)
        return
    
    # 单任务模式
    if not args.input:
        parser.print_help()
        sys.exit(1)
    
    # 如果没有指定输出文件，生成默认文件名
    output_file = args.output
    if not output_file:
        safe_name = "".join(c for c in args.input[:30] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f"report_{safe_name}_{timestamp}.md"
    
    asyncio.run(execute_task(args.input, output_file))


if __name__ == "__main__":
    main()
