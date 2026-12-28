// CI/CD pipeline: GitHub -> build images -> deploy with Docker Compose -> Selenium tests
pipeline {
  agent any
  environment {
    APP_URL = 'http://localhost'
  }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
        sh 'git log -1 --oneline'
      }
    }
    stage('Build Images') {
      steps {
        sh 'docker compose build'
      }
    }
    stage('Deploy') {
      steps {
        sh 'APP_VERSION=build-${BUILD_NUMBER} docker compose up -d'
      }
    }
    stage('Wait for App') {
      steps {
        sh '''
          for i in $(seq 1 30); do
            if curl -fs $APP_URL/api/health; then echo; echo "App is up"; exit 0; fi
            sleep 3
          done
          echo "App did not start"; exit 1
        '''
      }
    }
    stage('Selenium Tests') {
      steps {
        sh '/opt/selenium-venv/bin/pytest -v tests/ --junitxml=selenium-results.xml'
      }
    }
  }
  post {
    always {
      junit allowEmptyResults: true, testResults: 'selenium-results.xml'
      sh 'docker compose ps'
    }
  }
}
