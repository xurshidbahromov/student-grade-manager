pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        DOCKER_CLI = '/Applications/Docker.app/Contents/Resources/bin/docker'
        IMAGE_NAME = 'student-grade-manager'
        CONTAINER_NAME = 'grade-manager'
        DATA_VOLUME = 'student-grade-data'
        HOST_PORT = '5001'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Test') {
            steps {
                sh '''
                    "$DOCKER_CLI" run --rm \
                      -v "$WORKSPACE:/app:ro" \
                      -w /app \
                      python:3.12-slim \
                      sh -c '
                        pip install --no-cache-dir pytest -r requirements.txt &&
                        PYTHONPYCACHEPREFIX=/tmp/pycache python -m py_compile app.py grades.py test_grades.py &&
                        python -m pytest -v -p no:cacheprovider &&
                        python -c "from app import app; assert app.test_client().get(chr(47)).status_code == 200"
                      '
                '''
            }
        }

        stage('Build') {
            steps {
                sh '''
                    "$DOCKER_CLI" build \
                      -t "$IMAGE_NAME:$BUILD_NUMBER" .
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    "$DOCKER_CLI" rm -f "$CONTAINER_NAME" || true

                    "$DOCKER_CLI" run -d \
                      --name "$CONTAINER_NAME" \
                      -p "127.0.0.1:$HOST_PORT:5000" \
                      -v "$DATA_VOLUME:/data" \
                      "$IMAGE_NAME:$BUILD_NUMBER"
                '''
            }
        }

        stage('Verify') {
            steps {
                sh '''
                    sleep 3

                    curl --fail \
                      --retry 10 \
                      --retry-delay 2 \
                      --retry-all-errors \
                      --connect-timeout 5 \
                      --max-time 10 \
                      "http://127.0.0.1:$HOST_PORT/"
                '''
            }
        }
    }

    post {
        success {
            echo 'Application deployed successfully.'
        }

        failure {
            echo 'Pipeline failed. Check console output.'

            sh '''
                "$DOCKER_CLI" ps -a --filter "name=$CONTAINER_NAME" || true
                "$DOCKER_CLI" logs --tail 50 "$CONTAINER_NAME" || true
            '''
        }
    }
}
