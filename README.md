<!--
GitHub Profile README
Style: Research Notebook / Clean ML Engineer
Repo: cdexswzaq0110/cdexswzaq0110
-->

<!-- <p align="center">  -->
  <!-- <img src="https://raw.githubusercontent.com/cdexswzaq0110/cdexswzaq0110/main/research-notebook-header1.svg" alt="Huang Hua Yu - Aspiring Machine Learning Engineer" height="350" />  -->
  <!-- <img
    src="./serendipity.png"
    alt="serendipity~"
    width="100%"
  />
</p> -->
---

<p align="center">
  <img
    src="https://raw.githubusercontent.com/cdexswzaq0110/cdexswzaq0110/main/assets/terryh-snake.svg"
    width="100%"
    alt="Snake eating contribution cells and revealing TERRYH"
  />
</p>

---
<p align="center">
  <img src="./megumi.webp" alt="Megumi Katou GIF" width="640" />
</p>

<p align="center">
  <a href="https://cdexswzaq0110.github.io/wisdom-vision.html">
    <img src="./assets/agent-card.svg" width="100%" alt="Terminal card: TerryH, Machine Learning Engineer. What the Wisdom Vision capstone is built with, machine learning projects and live GitHub stats." />
  </a>
</p>

<p align="center">
  <a href="https://cdexswzaq0110.github.io/"><img src="https://img.shields.io/badge/Portfolio-0d1117?style=flat-square&logo=githubpages&logoColor=white" alt="Website" /></a>
  <a href="https://www.linkedin.com/in/%E6%A8%BA%E8%A3%95-%E9%BB%83-terryh/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="mailto:cdexswzaq0110@gmail.com"><img src="https://img.shields.io/badge/Email-D14836?style=flat-square&logo=gmail&logoColor=white" alt="Email" /></a>
  <img src="https://komarev.com/ghpvc/?username=cdexswzaq0110&label=views&color=db5a86&style=flat-square" alt="Profile views" />
</p>

### I'm TerryH Huang (黃樺裕), a machine learning engineer

I'm based in Taipei and hold a bachelor's degree in Information Management from Tamkang University. I have a foundation in data structures, algorithms and software development management, and hands-on experience in machine learning and deep learning. My work covers model development, data processing and system integration. After graduating I completed a 522-hour Python AI application engineer programme at the Institute for Information Industry (III).

**What I can work on**

- Build, train and evaluate machine learning models in Python (scikit-learn, TensorFlow / PyTorch)
- Data preprocessing, feature engineering, data cleaning and transformation
- Hyperparameter tuning, cross-validation and performance optimisation
- Compare and analyse machine learning algorithms, such as classification and regression models
- Develop AI applications: image recognition, natural language processing (NLP), large language models (LLM) and data analysis systems
- Read technical documents and implement the models or algorithms in them, with a foundation in linear algebra, calculus and statistics
- Work with a team on system development, version control (Git) and software engineering, with training in Agile / Scrum

### Technical skills

<p>
  <img src="https://skillicons.dev/icons?i=py,cpp,cs,java,sklearn,pytorch,tensorflow,opencv,fastapi,flask,docker,kubernetes,git,github,linux,mysql,postgres,aws&perline=9&theme=dark" alt="Python, C++, C#, Java, scikit-learn, PyTorch, TensorFlow, OpenCV, FastAPI, Flask, Docker, Kubernetes, Git, GitHub, Linux, MySQL, PostgreSQL, AWS" />
</p>

<table>
  <tr><td><b>Programming</b></td><td>Python, C/C++, SQL, C#, Java</td></tr>
  <tr><td><b>ML &amp; Modeling</b></td><td>scikit-learn, XGBoost, PyTorch, TensorFlow/Keras, OpenCV, YOLO</td></tr>
  <tr><td><b>LLM &amp; Agents</b></td><td>RAG, LangChain, Hugging Face, Tool Calling, Claude Code, Codex</td></tr>
  <tr><td><b>MLOps &amp; Production</b></td><td>Docker, Kubernetes, MLflow, CI/CD, Git/GitHub, Linux</td></tr>
  <tr><td><b>Backend &amp; Data</b></td><td>pandas, NumPy, FastAPI, Flask, REST API, MySQL, PostgreSQL, Oracle, AWS</td></tr>
  <tr><td><b>Languages</b></td><td>Chinese (native), English</td></tr>
</table>

### Projects

**[Wisdom Vision](https://cdexswzaq0110.github.io/wisdom-vision.html): indoor guidance for visually impaired people**<br>
*C/C++, Arduino, Python, YOLO*

- Six-person capstone, second place in the department's project competition. Computer vision recognises what is ahead, ultrasound measures the distance, and sound tells the user. I was responsible for the indoor positioning and the obstacle sensor.
- **Indoor positioning**: put up 29 markers around a classroom and fine-tuned a YOLOv8n object detection model on 615 images. Reading a marker gives the position. mAP50-95 on the test set is 0.947.
- **Model improvement**: a 2026 retest, done with AI, showed that once markers turn by 30 degrees the model reads only 5 of 29, because training had no rotation augmentation. The next version uses AprilTag, which read every marker in simulation. [Rebuild code](https://github.com/cdexswzaq0110/Indoor-Positioning-System)
- **Obstacle sensor**: wrote the ultrasonic sensor firmware in C++. Bluetooth would not connect to a teammate's app, so I moved to an ESP8266 over Wi-Fi, which did. [Firmware](https://github.com/cdexswzaq0110/Arduino_obstacle_avoidance)

**[Movie review sentiment analysis](https://github.com/cdexswzaq0110/machine-learning-labs/blob/main/Machine%20Learning%20with%20PyTorch%20and%20Scikit-Learn/ML_6.py): six classifiers compared**<br>
*Python, scikit-learn*

- Cleaned 50,000 IMDb reviews, turned them into TF-IDF features and trained six classifiers, including SVM and random forest.
- Tuned them with 5-fold cross-validation. SVM had the highest test accuracy at 0.90, followed by logistic regression at 0.89.

**[House price prediction](https://github.com/cdexswzaq0110/deep-learning-labs/blob/main/House%20price%20prediction%20model.ipynb): neural network regression**<br>
*Python, TensorFlow/Keras*

- Prepared 21,613 house records by splitting dates, standardising features and splitting the data, then trained a neural network regression model.
- Compared a smaller network, L2 and dropout against overfitting. L2 had the lowest error, about 12.7% of the mean price.

**More code**: [machine-learning-labs](https://github.com/cdexswzaq0110/machine-learning-labs) (feature selection, PCA / LDA, AdaBoost, learning curves), [deep-learning-labs](https://github.com/cdexswzaq0110/deep-learning-labs) and [data-structures-algorithms](https://github.com/cdexswzaq0110/data-structures-algorithms) (C++, with visualisations)

<p align="center"><sub>Also: <a href="https://github.com/cdexswzaq0110/Agora">Agora</a>, a code review workflow for AI coding tools (AI-assisted)</sub></p>
