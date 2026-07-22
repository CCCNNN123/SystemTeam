import json
import os
from typing import Dict, Any, List, Callable
from langchain_core.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForToolRun
from pydantic import BaseModel, Field
from langsmith import traceable


class MCPTool:
    def __init__(self, name: str, description: str, parameters: Dict[str, str], function: Callable):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.function = function

    def __call__(self, **kwargs) -> Dict[str, Any]:
        try:
            return self.function(**kwargs)
        except Exception as e:
            return {"success": False, "error": str(e)}


class MCPToolRegistry:
    def __init__(self):
        self._tools: Dict[str, MCPTool] = {}

    def register(self, name: str, description: str, parameters: Dict[str, str], function: Callable):
        self._tools[name] = MCPTool(name, description, parameters, function)

    def get(self, name: str) -> MCPTool:
        return self._tools.get(name)

    def call(self, name: str, **kwargs) -> Dict[str, Any]:
        tool = self.get(name)
        if not tool:
            return {
                "success": False,
                "error": f"未知工具: {name}。可用工具: {list(self._tools.keys())}"
            }
        return tool(**kwargs)

    def get_descriptions(self) -> str:
        descriptions = []
        for name, tool in self._tools.items():
            desc = f"- {name}: {tool.description}\n"
            desc += f"  参数: {', '.join(tool.parameters.keys())}\n"
            descriptions.append(desc)
        return "\n".join(descriptions)


@traceable(name="MCP-读取文件", run_type="tool")
def read_file_tool(file_path: str) -> Dict[str, Any]:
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
    try:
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


@traceable(name="MCP-搜索代码库", run_type="tool")
def search_codebase_tool(query: str, directory: str = ".") -> Dict[str, Any]:
    try:
        results = []
        for root, dirs, files in os.walk(directory):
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


@traceable(name="MCP-文本分析", run_type="tool")
def analyze_text_tool(text: str) -> Dict[str, Any]:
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


registry = MCPToolRegistry()
registry.register("read_file", "读取指定文件的内容", {"file_path": "文件路径"}, read_file_tool)
registry.register("write_file", "写入内容到指定文件", {"file_path": "文件路径", "content": "要写入的内容"}, write_file_tool)
registry.register("list_directory", "列出目录中的所有文件和子目录", {"dir_path": "目录路径"}, list_directory_tool)
registry.register("search_codebase", "在代码库中搜索包含特定内容的文件", {"query": "搜索关键词", "directory": "搜索目录"}, search_codebase_tool)
registry.register("analyze_text", "分析文本的统计信息（字符数、单词数、行数等）", {"text": "要分析的文本"}, analyze_text_tool)


def call_mcp_tool(tool_name: str, **kwargs) -> Dict[str, Any]:
    return registry.call(tool_name, **kwargs)


def get_mcp_tools_description() -> str:
    return registry.get_descriptions()


class ReadFileToolInput(BaseModel):
    file_path: str = Field(description="文件路径")


class ReadFileTool(BaseTool):
    name: str = "read_file"
    description: str = "读取指定文件的内容"
    args_schema: type[ReadFileToolInput] = ReadFileToolInput

    def _run(self, file_path: str, run_manager: CallbackManagerForToolRun | None = None) -> Dict[str, Any]:
        return read_file_tool(file_path)


class WriteFileToolInput(BaseModel):
    file_path: str = Field(description="文件路径")
    content: str = Field(description="要写入的内容")


class WriteFileTool(BaseTool):
    name: str = "write_file"
    description: str = "写入内容到指定文件"
    args_schema: type[WriteFileToolInput] = WriteFileToolInput

    def _run(self, file_path: str, content: str, run_manager: CallbackManagerForToolRun | None = None) -> Dict[str, Any]:
        return write_file_tool(file_path, content)
    
    def _call(self, *args, **kwargs):
        if args and isinstance(args[0], str):
            try:
                import json
                data = json.loads(args[0])
                return write_file_tool(data.get('file_path', ''), data.get('content', ''))
            except:
                pass
        return super()._call(*args, **kwargs)


class ListDirectoryToolInput(BaseModel):
    dir_path: str = Field(description="目录路径")


class ListDirectoryTool(BaseTool):
    name: str = "list_directory"
    description: str = "列出目录中的所有文件和子目录"
    args_schema: type[ListDirectoryToolInput] = ListDirectoryToolInput

    def _run(self, dir_path: str, run_manager: CallbackManagerForToolRun | None = None) -> Dict[str, Any]:
        return list_directory_tool(dir_path)


class SearchCodebaseToolInput(BaseModel):
    query: str = Field(description="搜索关键词")
    directory: str = Field(description="搜索目录", default=".")


class SearchCodebaseTool(BaseTool):
    name: str = "search_codebase"
    description: str = "在代码库中搜索包含特定内容的文件"
    args_schema: type[SearchCodebaseToolInput] = SearchCodebaseToolInput

    def _run(self, query: str, directory: str = ".", run_manager: CallbackManagerForToolRun | None = None) -> Dict[str, Any]:
        return search_codebase_tool(query, directory)


class AnalyzeTextToolInput(BaseModel):
    text: str = Field(description="要分析的文本")


class AnalyzeTextTool(BaseTool):
    name: str = "analyze_text"
    description: str = "分析文本的统计信息（字符数、单词数、行数等）"
    args_schema: type[AnalyzeTextToolInput] = AnalyzeTextToolInput

    def _run(self, text: str, run_manager: CallbackManagerForToolRun | None = None) -> Dict[str, Any]:
        return analyze_text_tool(text)


def get_langchain_tools() -> List[BaseTool]:
    return [
        ReadFileTool(),
        WriteFileTool(),
        ListDirectoryTool(),
        SearchCodebaseTool(),
        AnalyzeTextTool()
    ]