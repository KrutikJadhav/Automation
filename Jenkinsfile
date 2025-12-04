// Jenkinsfile (Windows agent)
pipeline {
  agent { label 'windows' } // change/remove label if you want 'any' or specific node

  environment {
    // If python isn't on PATH for the Jenkins service account, set full path here:
    // PYTHON = 'C:\\Python39\\python.exe'
    PYTHON = 'python' 
    VENV_DIR = '.venv'
  }

  options {
    // keep last 20 builds
    buildDiscarder(logRotator(numToKeepStr: '20'))
    // show timestamps in console
    timestamps()
    // allocate a pty-like console for better output (helpful on Windows)
    ansiColor('xterm')
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Prepare Python virtualenv') {
      steps {
        bat """
        if not exist %VENV_DIR% (
          %PYTHON% -m venv %VENV_DIR%
        )
        call %VENV_DIR%\\\\Scripts\\\\activate
        %VENV_DIR%\\\\Scripts\\\\python -m pip install --upgrade pip setuptools wheel
        if exist requirements.txt (
          %VENV_DIR%\\\\Scripts\\\\python -m pip install -r requirements.txt
        )
        """
      }
    }

    stage('Lint (optional)') {
      steps {
        bat """
        call %VENV_DIR%\\\\Scripts\\\\activate
        REM run flake8 if available; won't fail the build if missing
        %VENV_DIR%\\\\Scripts\\\\python -c "import importlib,sys; \
        sys.exit(0 if importlib.util.find_spec('flake8') else 0)"
        if exist .\\requirements.txt (
          call %VENV_DIR%\\\\Scripts\\\\python -m pip show flake8 >nul 2>&1 && (
            call %VENV_DIR%\\\\Scripts\\\\python -m flake8 || echo LINT FAILED
          ) || echo "flake8 not installed, skipping lint"
        ) else (
          echo "No requirements.txt — skipping lint"
        )
        """
      }
      // keep lint failures from failing the build; remove this `post` if you want strict lint
      post { unstable { echo 'Lint stage finished' } }
    }

    stage('Run tests') {
      steps {
        bat """
        call %VENV_DIR%\\\\Scripts\\\\activate
        REM Install pytest if tests directory exists or pytest.ini present
        if exist tests\\*.* (
          %VENV_DIR%\\\\Scripts\\\\python -m pip install pytest >nul 2>&1 || echo "pytest install failed"
          %VENV_DIR%\\\\Scripts\\\\python -m pytest --junitxml=reports\\junit-results.xml -q
        ) else (
          echo "No tests found (no tests folder)."
        )
        """
      }
    }

    stage('Package artifact') {
      steps {
        bat """
        call %VENV_DIR%\\\\Scripts\\\\activate
        if not exist build mkdir build
        REM create a zip of the repo excluding venv and build folder
        powershell -Command "Compress-Archive -Path (Get-ChildItem -Path . -Force | Where-Object { $_.Name -notin @('.git','%VENV_DIR%','build') }) -DestinationPath build\\artifact-%BRANCH_NAME%-%BUILD_NUMBER%.zip -Force"
        """
      }
    }

    stage('Optional: Run automation') {
      steps {
        bat """
        call %VENV_DIR%\\\\Scripts\\\\activate
        REM Change to the script you want to run (app.py or main script)
        if exist app.py (
          %VENV_DIR%\\\\Scripts\\\\python app.py
        ) else (
          echo "No app.py found — skipping run stage"
        )
        """
      }
    }
  }

  post {
    always {
      // collect test results if created
      junit allowEmptyResults: true, testResults: 'reports\\junit-results.xml'
      archiveArtifacts artifacts: 'build/**', allowEmptyArchive: true
      cleanWs()
    }
    success {
      echo "Build succeeded — artifacts archived (if any)."
    }
    unstable {
      echo "Build finished unstable (lint/test warnings)."
    }
    failure {
      echo "Build failed — check console output."
    }
  }
}
