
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
                    kubectl rollout status deployment/python-deployment

                    kubectl get deployments

                    kubectl get pods -o wide

                    echo "===== Deployment Details ====="
                    kubectl describe deployment python-deployment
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
