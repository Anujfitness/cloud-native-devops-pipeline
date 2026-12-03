pipeline {
    agent { label 'linux-docker' }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(name: 'DEPLOY_TO_EKS', defaultValue: false, description: 'Deploy to EKS after image push. Requires AWS CLI and kubectl on this Jenkins agent.')
    }

    environment {
        DOCKER_IMAGE = 'anujkhanduri/cloud-native-devops-pipeline'
        AWS_REGION   = 'ap-south-1'
        CLUSTER_NAME = 'anuj-eks-cluster'
        K8S_NAMESPACE = 'cloud-native'
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Unit tests') {
            steps {
                sh 'python3 -m pip install --user -r app/requirements.txt'
                sh 'python3 -m unittest discover -s app -p "test_*.py" -v'
            }
        }

        stage('Build image') {
            steps {
                script { env.IMAGE_TAG = "${env.BUILD_NUMBER}-${env.GIT_COMMIT.take(7)}" }
                sh 'docker build --pull -t $DOCKER_IMAGE:$IMAGE_TAG ./app'
            }
        }

        stage('Trivy scan') {
            steps {
                sh 'trivy image --exit-code 1 --severity HIGH,CRITICAL --ignore-unfixed $DOCKER_IMAGE:$IMAGE_TAG'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh '''#!/bin/sh
                        set +x
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push "$DOCKER_IMAGE:$IMAGE_TAG"
                        docker tag "$DOCKER_IMAGE:$IMAGE_TAG" "$DOCKER_IMAGE:latest"
                        docker push "$DOCKER_IMAGE:latest"
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to EKS') {
            when { expression { return params.DEPLOY_TO_EKS } }
            steps {
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-credentials']]) {
                    sh '''#!/bin/sh
                        set -e
                        aws eks update-kubeconfig --region "$AWS_REGION" --name "$CLUSTER_NAME"
                        kubectl apply -f k8s/namespace.yaml
                        kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
                        kubectl set image deployment/flask-app flask-container="$DOCKER_IMAGE:$IMAGE_TAG" -n "$K8S_NAMESPACE"
                        kubectl rollout status deployment/flask-app -n "$K8S_NAMESPACE" --timeout=180s
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f || true'
        }
    }
}
