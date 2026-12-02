```groovy
pipeline {

    agent any

    // Automatically clean old build history
    options {
        buildDiscarder(
            logRotator(
                numToKeepStr: '5',
                daysToKeepStr: '5'
            )
        )
    }

    environment {
        IMAGE_NAME = "kavyashreeh/pytho-docker-project"
        AWS_REGION = "ap-south-1"
        SECRET_NAME = "dockerhub/credentials"
    }

    stages {

        stage('Checkout Code') {
            steps {
                echo 'Downloading code from GitHub'
                checkout scm
            }
        }

        stage('Docker Build') {
            steps {
                echo 'Building Docker Image'

                sh '''
                    docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Docker Tag') {
            steps {
                echo 'Tagging Docker Image'

                sh '''
                    docker tag ${IMAGE_NAME}:${BUILD_NUMBER} ${IMAGE_NAME}:latest
                '''
            }
        }

        stage('Docker Login and Push') {
            steps {
                sh '''
                    set +x
                    set -e

                    export DOCKER_CONFIG=$(mktemp -d)
                    trap 'docker logout >/dev/null 2>&1 || true; unset SECRET_JSON DOCKER_USER DOCKER_PASS; rm -rf "$DOCKER_CONFIG"' EXIT

                    echo "Retrieving Docker Hub credentials from AWS Secrets Manager"

                    SECRET_JSON=$(aws secretsmanager get-secret-value \
                        --secret-id "$SECRET_NAME" \
                        --region "$AWS_REGION" \
                        --query SecretString \
                        --output text)

                    DOCKER_USER=$(echo "$SECRET_JSON" | jq -r '."docker-username"')
                    DOCKER_PASS=$(echo "$SECRET_JSON" | jq -r '."docker-password"')

                    if [ -z "$DOCKER_USER" ] || [ -z "$DOCKER_PASS" ] ||
                       [ "$DOCKER_USER" = "null" ] || [ "$DOCKER_PASS" = "null" ]; then
                        echo "ERROR: Docker Hub credentials are missing"
                        exit 1
                    fi

                    echo "Docker Hub credentials retrieved successfully"

                    echo "$DOCKER_PASS" | docker login \
                        -u "$DOCKER_USER" --password-stdin

                    echo "Pushing versioned Docker image"
                    docker push ${IMAGE_NAME}:${BUILD_NUMBER}

                    echo "Pushing latest Docker image"
                    docker push ${IMAGE_NAME}:latest

                    echo "Docker images pushed successfully"
                '''
            }
        }

        stage('Check Kubernetes Connection') {
            steps {
                echo 'Checking Kubernetes cluster connection'
                sh 'kubectl get nodes'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    echo "Applying Kubernetes deployment configuration"

                    kubectl apply -f k8s/deployment.yaml

                    echo "Updating deployment with new Docker image"

                    kubectl set image deployment/python-deployment \
                        python-container=${IMAGE_NAME}:${BUILD_NUMBER}
                '''
            }
        }

        stage('Verify Deployment') {
            steps {
                sh '''
                    echo "===== Deployment Status ====="
                    kubectl get deployment python-deployment

                    echo "===== Deployment Description ====="
                    kubectl describe deployment python-deployment

                    echo "===== Pod Status ====="
                    kubectl get pods -l app=python-app -o wide

                    echo "===== Pod Description ====="
                    kubectl describe pods -l app=python-app

                    echo "===== Kubernetes Events ====="
                    kubectl get events --sort-by='.lastTimestamp'

                    echo "===== Rollout Status ====="
                    kubectl rollout status deployment/python-deployment --timeout=180s

                    echo "===== Verification Completed ====="
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: Docker image pushed and Kubernetes deployment completed!'
        }

        failure {
            echo 'FAILED: Check Jenkins Console Output.'
        }
    }
}
```