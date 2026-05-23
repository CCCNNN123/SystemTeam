"""
Flask Web 应用 - 分层多智能体系统前端服务
"""

from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from dotenv import load_dotenv
import asyncio
import json
import traceback
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

# 延迟导入和创建智能体系统实例
agent_system = None

def get_agent_system():
    """获取或创建智能体系统实例"""
    global agent_system
    if agent_system is None:
        from main import InteractiveAgentSystem
        logger.info("初始化智能体系统...")
        agent_system = InteractiveAgentSystem()
    return agent_system

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/api/process', methods=['POST'])
def process_request():
    """处理用户请求"""
    try:
        data = request.get_json()
        user_input = data.get('user_input', '')
        
        if not user_input:
            return jsonify({"success": False, "error": "用户输入不能为空"}), 400
        
        logger.info(f"开始处理请求: {user_input[:50]}...")
        
        # 获取智能体系统实例
        system = get_agent_system()
        
        # 执行智能体系统
        result = asyncio.run(system.process_request(user_input))
        
        logger.info("请求处理完成")
        
        return jsonify({
            "success": True,
            "final_report": result.get("final_report", ""),
            "task_breakdown": result.get("task_breakdown", {}),
            "tech_team_result": result.get("tech_team_result", ""),
            "dev_team_result": result.get("dev_team_result", ""),
            "business_team_result": result.get("business_team_result", ""),
            "content_team_result": result.get("content_team_result", "")
        })
    
    except Exception as e:
        error_msg = f"处理请求时发生错误: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return jsonify({"success": False, "error": error_msg}), 500

@app.route('/api/process_stream', methods=['POST'])
def process_stream():
    """流式处理用户请求"""
    try:
        data = request.get_json()
        user_input = data.get('user_input', '')
        
        if not user_input:
            return jsonify({"success": False, "error": "用户输入不能为空"}), 400
        
        logger.info(f"开始流式处理请求: {user_input[:50]}...")
        
        async def generate():
            system = get_agent_system()
            result = await system.process_request(user_input)
            yield json.dumps({
                "success": True,
                "final_report": result.get("final_report", ""),
                "task_breakdown": result.get("task_breakdown", {}),
                "stage": "completed"
            })
        
        return Response(stream_with_context(generate()), mimetype='application/json')
    
    except Exception as e:
        error_msg = f"流式处理请求时发生错误: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return jsonify({"success": False, "error": error_msg}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)