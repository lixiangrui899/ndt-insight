import requests
import streamlit as st
import pandas as pd

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="NDT Insight", page_icon="🔍", layout="wide")

def api_get(path: str):
    response = requests.get(f"{API_BASE_URL}{path}", timeout=10)
    response.raise_for_status()
    return response.json()

def api_post_json(path: str, json_data: dict):
    response = requests.post(f"{API_BASE_URL}{path}", json=json_data, timeout=10)
    response.raise_for_status()
    return response.json()

def api_post_file(path: str, file_obj):
    files = {"file": (file_obj.name, file_obj.getvalue(), "text/csv")}
    response = requests.post(f"{API_BASE_URL}{path}", files=files, timeout=30)
    response.raise_for_status()
    return response.json()

def show_backend_status():
    st.sidebar.subheader("Backend Status")
    try:
        data = api_get("/")
        st.sidebar.success(data["message"])
    except Exception:
        st.sidebar.error("API Error: Failed to retrieve backend status")
        st.sidebar.code("uvicorn backend.app.main:app --reload")

def create_task_section():
    st.header("Create New Inspection Task")
    with st.form("create_task_form"):
        task_name = st.text_input("任务名称", value="球阀内漏检测实验01")
        object_name = st.text_input("检测对象", value="工业球阀")
        inspection_type = st.text_input("检测类型", value="声学信号检测")
        description = st.text_area("任务备注", value="第一组测试数据")
        submitted = st.form_submit_button("Create Task")
    if submitted:
        payload = {
            "task_name": task_name,
            "object_name": object_name,
            "inspection_type": inspection_type,
            "description": description
        }
        try:
            result = api_post_json("/tasks/", payload)
            st.success(f"Task created with ID: {result['id']}")
            st.json(result)
        except requests.exceptions.HTTPError as exc:
            st.error(f"创建任务失败:{exc.response.text}")
        except Exception as exc:
            st.error(f"创建任务失败: {exc}")

def task_list_section():
    st.header("2. 检测任务列表")
    try:
        tasks = api_get("/tasks")
    except Exception as exc:
        st.error(f"获取任务列表失败: {exc}")
        return None
    if not tasks:
        st.info("No tasks found. Please create a task first.")
        return None
    task_df = pd.DataFrame(tasks)
    st.dataframe(task_df, use_container_width=True)
    task_options = {f"{task['id']}: {task['task_name']}": task['id']
                    for task in tasks}
    selected_task = st.selectbox("Select a task to view details", options=list(task_options.keys()))
    selected_task_id = task_options[selected_task]
    st.session_state["selected_task_id"] = selected_task_id
    st.success(f"Selected Task ID: {selected_task_id}")
    return selected_task_id

def upload_file_section(task_id: int):
    st.header("3. 上传检测数据 (CSV)")
    uploaded_file = st.file_uploader("请上传CSV文件", type=["csv"])
    if uploaded_file is not None:
        st.write("已选择文件:", uploaded_file.name)
        if st.button("上传到当前任务"):
            try:
                result = api_post_file(
                    f"/tasks/{task_id}/files", 
                    uploaded_file,
                )
                st.success("文件上传成功")
                st.json(result)
                st.session_state["latest_file_id"] = result["id"]
            except requests.exceptions.HTTPError as exc:
                st.error(f"文件上传失败: {exc.response.text}")
            except Exception as exc:
                st.error(f"文件上传失败: {exc}")

def task_files_section(task_id: int):
    st.header("4. 任务相关文件列表")
    try:
        files = api_get(f"/tasks/{task_id}/files")
    except Exception as exc:
        st.error(f"获取文件列表失败: {exc}")
        return None
    if not files:
        st.info("当前任务没有相关文件。请上传文件后刷新查看。")
        return None
    files_df = pd.DataFrame(files)
    st.dataframe(files_df, use_container_width=True)
    file_options = {f"{file['id']}: {file['file_name']}": file['id']
                    for file in files}
    selected_file = st.selectbox("选择一个文件预览内容", options=list(file_options.keys()))
    selected_file_id = file_options[selected_file]
    st.session_state["selected_file_id"] = selected_file_id
    return selected_file_id

def csv_preview_section(file_id: int):
    st.header("5. CSV文件预览")
    if st.button("刷新预览"):
        try:
            preview = api_get(f"/files/{file_id}/preview")
            st.subheader(f"文件: {preview['file_name']}")
            col1, col2, col3 = st.columns(3)
            col1.metric("文件ID", preview["file_id"])
            col1.metric("行数", preview["row_count"])
            col1.metric("列数", preview["column_count"])
            st.write("列名：")
            st.code(", ".join(preview["columns"]))
            st.subheader("数据预览 (前20行)")
            preview_df = pd.DataFrame(preview["preview"])
            st.dataframe(preview_df, use_container_width=True)
        except requests.exceptions.HTTPError as exc:
            st.error(f"获取CSV预览失败: {exc.response.text}")
        except Exception as exc:
            st.error(f"获取CSV预览失败: {exc}")

def main():
    st.title("🔍 NDT Insight - 无损检测数据管理平台")
    st.caption("使用Streamlit构建的前端界面，连接FastAPI后端进行任务管理和数据上传")
    show_backend_status()
    st.markdown(
        """
        第一周目标：  
        **创建检测任务 → 上传 CSV → 保存到 SQLite → 预览 CSV 数据**
        """
    )
    create_task_section()
    st.divider()
    selected_task_id = task_list_section()
    if selected_task_id is None:
        st.info("请先创建一个检测任务，然后刷新页面。")
        return
    st.divider()
    upload_file_section(selected_task_id)
    st.divider()
    selected_file_id = task_files_section(selected_task_id)
    if selected_file_id is not None:
        st.divider()
        csv_preview_section(selected_file_id)

if __name__ == "__main__":
    main()
