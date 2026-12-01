// Lab 7 - CI/CD pipeline for the Student Grade API (Declarative Pipeline)
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 30, unit: 'MINUTES')
    }

    // Jenkins on a laptop cannot receive GitHub webhooks, so it polls the repo every ~2 minutes
    triggers {
        pollSCM('H/2 * * * *')
    }

    parameters {
        booleanParam(name: 'REQUIRE_APPROVAL', defaultValue: false,
                     description: 'Pause for manual approval before deploying to production')
    }

    environment {
        IMAGE_NAME   = 'grade-api'
        IMAGE_TAG    = "${env.BUILD_NUMBER}"
        APP_NETWORK  = 'cicd-net'
        STAGING_NAME = 'grade-api-staging'
        PROD_NAME    = 'grade-api-prod'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --pretty=format:"Commit %h by %an: %s"'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet --upgrade pip
                    pip install --quiet -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '. .venv/bin/activate && flake8 app tests'
            }
        }

        stage('Unit Test') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    pytest --junitxml=reports/junit.xml \
                           --cov=app --cov-report=term --cov-report=xml:reports/coverage.xml
                '''
            }
            post {
                always {
                    junit 'reports/junit.xml'
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build --build-arg APP_VERSION=${IMAGE_TAG} \
                                 -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest .
                    docker image ls ${IMAGE_NAME}
                '''
            }
        }

        stage('Deploy to Staging') {
            steps {
                sh '''
                    docker rm -f ${STAGING_NAME} || true
                    docker run -d --name ${STAGING_NAME} --network ${APP_NETWORK} \
                               -p 5001:5000 ${IMAGE_NAME}:${IMAGE_TAG}
                '''
            }
        }

        stage('Smoke Test') {
            steps {
                sh '''
                    for i in $(seq 1 10); do
                        if curl -fs http://${STAGING_NAME}:5000/health; then
                            echo ""
                            echo "Health check passed"
                            curl -fs http://${STAGING_NAME}:5000/api/grade/86
                            echo ""
                            exit 0
                        fi
                        echo "Waiting for app to start... ($i/10)"
                        sleep 3
                    done
                    echo "Smoke test FAILED"
                    docker logs ${STAGING_NAME}
                    exit 1
                '''
            }
        }

        stage('Approval') {
            when { expression { return params.REQUIRE_APPROVAL } }
            steps {
                timeout(time: 10, unit: 'MINUTES') {
                    input message: "Deploy build #${env.BUILD_NUMBER} to production?", ok: 'Deploy'
                }
            }
        }

        stage('Deploy to Production') {
            steps {
                sh '''
                    docker rm -f ${PROD_NAME} || true
                    docker run -d --name ${PROD_NAME} --restart unless-stopped \
                               --network ${APP_NETWORK} -p 5000:5000 ${IMAGE_NAME}:${IMAGE_TAG}
                    for i in $(seq 1 10); do
                        curl -fs http://${PROD_NAME}:5000/health && echo "" && exit 0
                        sleep 3
                    done
                    echo "Production health check FAILED"; docker logs ${PROD_NAME}; exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'docker rm -f ${STAGING_NAME} || true'
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
        success {
            echo "Build #${env.BUILD_NUMBER} deployed. Open http://localhost:5000 on your laptop."
            sh 'docker image prune -f'
        }
        failure {
            echo 'Pipeline failed - production was NOT changed.'
        }
        cleanup {
            cleanWs()
        }
    }
}
