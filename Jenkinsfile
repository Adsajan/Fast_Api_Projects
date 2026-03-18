pipeline {
  agent any

  triggers {
    // Trigger build on GitHub webhook push.
    githubPush()
  }

  environment {
    // Image name used for build and deployment.
    IMAGE_NAME = "fastapi-todo"
  }

  stages {
    stage("Checkout") {
      steps {
        // Fetch the repository source code.
        checkout scm
      }
    }

    stage("Build Docker Image") {
      steps {
        // Build the FastAPI Docker image.
        sh "docker build -t ${IMAGE_NAME}:latest ."
      }
    }

    stage("Deploy") {
      steps {
        // Deploy using docker compose for a simple server setup.
        sh "docker compose up -d --build"
      }
    }
  }

  post {
    always {
      // Clean up dangling images to keep the agent lean.
      sh "docker image prune -f"
    }
  }
}
