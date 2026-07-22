"""
Flask Web 应用 - SystemTeam 前端服务
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from dotenv import load_dotenv
import asyncio
import json
import traceback
import logging
import queue
import threading
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

agent_system = None


def get_agent_system():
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
    return render_template('index.html')


@app.route('/api/process', methods=['POST'])
def process_request():
    try:
        data = request.get_json()
        user_input = data.get('user_input', '')
        if not user_input:
            return jsonify({"success": False, "error": "用户输入不能为空"}), 400

        logger.info(f"处理: {user_input[:50]}...")
        system = get_agent_system()
        result = asyncio.run(system.process_request(user_input))
        logger.info("处理完成")

        return jsonify({
            "success": True,
            "final_report": result.get("final_report", ""),
            "task_breakdown": result.get("task_breakdown", {}),
            "tech_team_result": result.get("tech_team_result", ""),
            "dev_team_result": result.get("dev_team_result", ""),
            "business_team_result": result.get("business_team_result", ""),
            "content_team_result": result.get("content_team_result", ""),
            "generated_files": result.get("generated_files", []),
            "project_id": result.get("project_id", ""),
            "mode": result.get("mode", "")
        })
    except Exception as e:
        logger.error(f"错误: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({"success": False, "error": str(e)[:200]}), 500


@app.route('/api/process_stream', methods=['POST'])
def process_stream():
    try:
        data = request.get_json()
        user_input = data.get('user_input', '')
        if not user_input:
            return jsonify({"success": False, "error": "用户输入不能为空"}), 400

        logger.info(f"流式处理: {user_input[:50]}...")

        def generate():
            from config import get_progress_queue

            _progress_queue = get_progress_queue()
            _start = datetime.now()

            def _ts():
                return f"{(datetime.now() - _start).total_seconds():.1f}s"

            result_container = [None]
            error_container = [None]

            def run_async():
                try:
                    system = get_agent_system()
                    result_container[0] = asyncio.run(system.process_request(user_input))
                except Exception as e:
                    error_container[0] = e

            task_thread = threading.Thread(target=run_async, daemon=True)
            task_thread.start()

            while task_thread.is_alive() or not _progress_queue.empty():
                try:
                    item = _progress_queue.get(timeout=0.2)
                    msg = item.get("message", "")
                    # Build SSE event matching frontend expectations
                    evt = {
                        "stage": item.get("stage", "action"),
                        "ts": _ts(),
                        "message": msg,
                    }
                    if item.get("team"):
                        evt["team"] = item["team"]
                    if item.get("extra"):
                        evt["extra"] = item["extra"]
                    yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"
                except queue.Empty:
                    continue

            task_thread.join()

            if error_container[0]:
                e = error_container[0]
                logger.error(f"处理错误: {str(e)}")
                yield f"data: {json.dumps({'stage': 'error', 'message': str(e)[:200]}, ensure_ascii=False)}\n\n"
                return

            result = result_container[0] or {}
            final_data = {
                "stage": "result",
                "final_report": result.get("final_report", ""),
                "task_breakdown": result.get("task_breakdown", {}),
                "tech_team_result": result.get("tech_team_result", ""),
                "dev_team_result": result.get("dev_team_result", ""),
                "business_team_result": result.get("business_team_result", ""),
                "content_team_result": result.get("content_team_result", ""),
                "generated_files": result.get("generated_files", []),
                "project_id": result.get("project_id", ""),
                "mode": result.get("mode", ""),
                "success": True
            }
            yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"

        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
                'Access-Control-Allow-Origin': '*',
                'X-Accel-Buffering': 'no'
            })

    except Exception as e:
        logger.error(f"流式错误: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({"success": False, "error": str(e)[:200]}), 500


@app.route('/api/feedback', methods=['POST'])
def feedback():
    try:
        data = request.get_json()
        project_id = data.get('project_id', '')
        feedback = data.get('feedback', '')
        if not project_id or not feedback:
            return jsonify({"success": False, "error": "项目ID和反馈内容不能为空"}), 400

        logger.info(f"保存反馈: {project_id}")
        system = get_agent_system()
        result = system.save_feedback(project_id, feedback)

        return jsonify({"success": True, "message": "反馈已保存"})
    except Exception as e:
        logger.error(f"反馈错误: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({"success": False, "error": str(e)[:200]}), 500


@app.route('/api/projects', methods=['GET'])
def list_projects():
    try:
        system = get_agent_system()
        projects = system.list_projects()
        return jsonify({"success": True, "projects": projects})
    except Exception as e:
        logger.error(f"获取项目列表错误: {str(e)}")
        return jsonify({"success": False, "error": str(e)[:200]}), 500


@app.route('/health')
def health():
    return jsonify({"status": "healthy"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
