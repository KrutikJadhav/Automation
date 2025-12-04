// Jenkinsfile (Declarative) - Python project example
pipeline {
  agent any

  environment {
    // If you added a GitHub token in Jenkins credentials as 'github-token'
    GITHUB_TOKEN = credentials('github-token') // optional: used for posting statuses, etc.
    PYTHONUNBUFFERED = "1"
  }

  options {
    skipDefaultCheckout(true)
    buildDiscarder(logRotator(numToKeepStr: '20'))
    timestamps()
  }

  stages {
    stage('Checkout') {
      steps {
        // Checkout current branch (works for Multibranch and Pipeline from SCM)
        checkout scm
      }
    }

    stage('Setup Python') {
      steps {
        script {
          // If using linux agent with python3 installed
          sh '''
            python3 -m venv .venv
            . .venv/bin/activate
            python -m pip install --upgrade pip
            if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
          '''
        }
      }
    }

    stage('Lint') {
      steps {
        script {
          // run flake8 if available; ignore if not.
          sh '''
            if command -v flake8 >/dev/null 2>&1; then
              flake8 || true
            else
              echo "flake8 not installed, skipping lint"
            fi
          '''
        }
      }
      // optional: do not fail build on lint; adjust as you like
    }

    stage('Test') {
      steps {
        script {
          sh '''
            if [ -f pytest.ini ] || [ -d tests ]; then
              pip install pytest || true
              pytest -q || exit 1
            else
              echo "No tests detected"
            fi
          '''
        }
      }
    }

    stage('Build Artifact') {
      steps {
        script {
          // If you want a zip artifact
          sh '''
            mkdir -p build
            zip -r build/artifact-${GIT_COMMIT:0:7}.zip . -x .git\\* .venv\\* build\\*
          '''
        }
      }
    }

    stage('Docker Build (optional)') {
      when {
        expression { fileExists('Dockerfile') }
      }
      steps {
        script {
          // Requires Docker installed on agent/cloud node
          sh '''
            docker build -t myimage:${GIT_COMMIT:0:7} .
            # Optionally push to registry (login required)
          '''
        }
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: 'build/**', allowEmptyArchive: true
      junit allowEmptyResults: true, testResults: '**/test-reports/*.xml' // if you produce junit xml
      cleanWs()
    }
    success {
      echo "Build succeeded"
    }
    failure {
      echo "Build failed"
    }
  }
}
