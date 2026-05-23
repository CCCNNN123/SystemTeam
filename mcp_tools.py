"""
MCP (Model Context Protocol) 工具集
提供智能体可调用的外部工具和能力
"""

import json
import os
from typing import Dict, Any, List
from langsmith import traceable


# 文件系统工具
@traceable(name="MCP-读取文件", run_type="tool")
def read_file_tool(file_path: str) -> Dict[str, Any]:
    """读取文件内容"""
    try:
        if not os.path.exists(file_path):
            return {"success": False, "error": f"文件不存在: {file_path}"}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            "success": True,
            "file_path": file_path,
            "content": content,
            "size": len(content)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@traceable(name="MCP-写入文件", run_type="tool")
def write_file_tool(file_path: str, content: str) -> Dict[str, Any]:
    """写入文件内容"""
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "success": True,
            "file_path": file_path,
            "message": "文件写入成功",
            "size": len(content)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@traceable(name="MCP-列出目录", run_type="tool")
def list_directory_tool(dir_path: str) -> Dict[str, Any]:
    """列出目录内容"""
    try:
        if not os.path.exists(dir_path):
            return {"success": False, "error": f"目录不存在: {dir_path}"}
        
        items = os.listdir(dir_path)
        result = []
        for item in items:
            full_path = os.path.join(dir_path, item)
            is_dir = os.path.isdir(full_path)
            result.append({
                "name": item,
                "type": "directory" if is_dir else "file",
                "path": full_path
            })
        
        return {
            "success": True,
            "directory": dir_path,
            "items": result,
            "count": len(result)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# 搜索工具
@traceable(name="MCP-搜索代码库", run_type="tool")
def search_codebase_tool(query: str, directory: str = ".") -> Dict[str, Any]:
    """在代码库中搜索相关内容（简化版）"""
    try:
        results = []
        for root, dirs, files in os.walk(directory):
            # 跳过隐藏目录和虚拟环境
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '.venv']
            
            for file in files:
                if file.endswith(('.py', '.js', '.ts', '.md', '.txt')):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            if query.lower() in content.lower():
                                results.append({
                                    "file": file_path,
                                    "preview": content[:200] + "..." if len(content) > 200 else content
                                })
                    except:
                        continue
        
        return {
            "success": True,
            "query": query,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# 数据分析工具
@traceable(name="MCP-文本分析", run_type="tool")
def analyze_text_tool(text: str) -> Dict[str, Any]:
    """分析文本统计信息"""
    try:
        words = text.split()
        lines = text.split('\n')
        
        return {
            "success": True,
            "statistics": {
                "characters": len(text),
                "words": len(words),
                "lines": len(lines),
                "avg_word_length": sum(len(w) for w in words) / max(len(words), 1)
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# MCP 工具注册表
MCP_TOOLS = {
    "read_file": {
        "name": "read_file",
        "description": "读取指定文件的内容",
        "parameters": {
            "file_path": "文件路径"
        },
        "function": read_file_tool
    },
    "write_file": {
        "name": "write_file",
        "description": "写入内容到指定文件",
        "parameters": {
            "file_path": "文件路径",
            "content": "要写入的内容"
        },
        "function": write_file_tool
    },
    "list_directory": {
        "name": "list_directory",
        "description": "列出目录中的所有文件和子目录",
        "parameters": {
            "dir_path": "目录路径"
        },
        "function": list_directory_tool
    },
    "search_codebase": {
        "name": "search_codebase",
        "description": "在代码库中搜索包含特定内容的文件",
        "parameters": {
            "query": "搜索关键词",
            "directory": "搜索目录（可选，默认为当前目录）"
        },
        "function": search_codebase_tool
    },
    "analyze_text": {
        "name": "analyze_text",
        "description": "分析文本的统计信息（字符数、单词数、行数等）",
        "parameters": {
            "text": "要分析的文本"
        },
        "function": analyze_text_tool
    }
}


def call_mcp_tool(tool_name: str, **kwargs) -> Dict[str, Any]:
    """
    调用 MCP 工具
    
    Args:
        tool_name: 工具名称
        **kwargs: 工具参数
    
    Returns:
        工具执行结果
    """
    if tool_name not in MCP_TOOLS:
        return {
            "success": False,
            "error": f"未知工具: {tool_name}。可用工具: {list(MCP_TOOLS.keys())}"
        }
    
    try:
        tool = MCP_TOOLS[tool_name]
        result = tool["function"](**kwargs)
        return result
    except Exception as e:
        return {
            "success": False,
            "error": f"工具执行失败: {str(e)}"
        }


def get_mcp_tools_description() -> str:
    """获取所有 MCP 工具的描述信息"""
    descriptions = []
    for name, tool in MCP_TOOLS.items():
        desc = f"- {name}: {tool['description']}\n"
        desc += f"  参数: {', '.join(tool['parameters'].keys())}\n"
        descriptions.append(desc)
    
    return "\n".join(descriptions)
