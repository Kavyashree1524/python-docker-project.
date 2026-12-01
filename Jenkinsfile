
pipeline {

    agent any

    environment {
        IMAGE_NAME = "kavyashreeh/pytho-docker-project"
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
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {

                    sh '''
                        echo "$DOCKER_PASS" | docker login \
                        -u "$DOCKER_USER" --password-stdin

                        docker push ${IMAGE_NAME}:${BUILD_NUMBER}

                        docker push ${IMAGE_NAME}:latest

                        docker logout
                    '''
                }
            }
        }
        // 5. Check Kubernetes connection
        stage('Check Kubernetes Connection') {
            steps {
                sh 'kubectl get nodes'
            }
        }

        // 6. Deploy application to Kubernetes
        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    kubectl set image deployment/python-deployment \
                    python-container=${IMAGE_NAME}:${BUILD_NUMBER} \
                    --record=false || \
                    kubectl apply -f k8s/deployment.yaml
                '''
            }
        }

        // 7. Verify deployment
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

                    echo "===== Container Image Details ====="
                    kubectl get pods -l app=python-app \
                    -o jsonpath='{range .items[*]}{.metadata.name}{" => "}{.status.containerStatuses[0].image}{" | "}{.status.containerStatuses[0].imageID}{"\n"}{end}'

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
