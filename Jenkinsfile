// AnceTree: GitHub → Jenkins → Docker Build → Docker Hub → Kubernetes (NodePort)
// Required Jenkins credentials (Manage Jenkins → Credentials):
//   - docker-hub-credentials (Username and password) — Docker Hub login
//   - kubeconfig-ancestree (Secret file) — kubeconfig for kubectl
// App DB secret: create once in cluster (see docs/CICD-CREDENTIALS.md) or add Jenkins credential and uncomment the "Create K8s secret" stage.

pipeline {
  agent any

  environment {
    DOCKER_IMAGE = 'ancetree'
    // Set DOCKER_HUB_USER in Jenkins (Manage Jenkins → System → Global properties) or per-job env
    DOCKER_HUB_IMAGE = "${env.DOCKER_HUB_USER ?: 'your-dockerhub-username'}/${DOCKER_IMAGE}"
    K8S_NAMESPACE = 'ancetree'
  }

  options {
    buildDiscarder(logRotator(numToKeepStr: '10'))
    timeout(time: 15, unit: 'MINUTES')
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Docker Build') {
      steps {
        script {
          docker.build("${DOCKER_IMAGE}:${env.BUILD_NUMBER}")
          docker.build("${DOCKER_IMAGE}:latest")
        }
      }
    }

    stage('Push to Docker Hub') {
      steps {
        withCredentials([usernamePassword(
          credentialsId: 'docker-hub-credentials',
          usernameVariable: 'DOCKER_USER',
          passwordVariable: 'DOCKER_PASS'
        )]) {
          sh '''
            echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
            docker tag ''' + "${DOCKER_IMAGE}:${env.BUILD_NUMBER}" + ''' ''' + "${DOCKER_HUB_IMAGE}:${env.BUILD_NUMBER}" + '''
            docker tag ''' + "${DOCKER_IMAGE}:latest" + ''' ''' + "${DOCKER_HUB_IMAGE}:latest" + '''
            docker push ''' + "${DOCKER_HUB_IMAGE}:${env.BUILD_NUMBER}" + '''
            docker push ''' + "${DOCKER_HUB_IMAGE}:latest" + '''
          '''
        }
      }
    }

    // Optional: create/update K8s secret from Jenkins credential (so DB password never in Git).
    // Uncomment and add Jenkins credential ID 'ancetree-db-secret' (Username and password or separate Secret text).
    // stage('Create K8s secret') {
    //   steps {
    //     withCredentials([kubeconfigContent(credentialsId: 'kubeconfig-ancestree', variable: 'KUBECONFIG_CONTENT')]) {
    //       withCredentials([usernamePassword(credentialsId: 'ancetree-db-secret', usernameVariable: 'MYSQL_USER', passwordVariable: 'MYSQL_PASSWORD')]) {
    //         sh '''
    //           echo "$KUBECONFIG_CONTENT" > /tmp/kubeconfig && chmod 600 /tmp/kubeconfig
    //           export KUBECONFIG=/tmp/kubeconfig
    //           kubectl create secret generic ancestree-db-secret -n ancestree \\
    //             --from-literal=MYSQL_USER=$MYSQL_USER \\
    //             --from-literal=MYSQL_PASSWORD=$MYSQL_PASSWORD \\
    //             --from-literal=MYSQL_ROOT_PASSWORD=$MYSQL_PASSWORD \\
    //             --from-literal=MYSQL_DATABASE=ancetree_db \\
    //             --from-literal=MYSQL_HOST=mysql \\
    //             --from-literal=SECRET_KEY=change-me-or-use-secret-text \\
    //             --dry-run=client -o yaml | kubectl apply -f -
    //         '''
    //       }
    //     }
    //   }
    // }

    stage('Deploy to Kubernetes') {
      steps {
        withCredentials([file(credentialsId: 'kubeconfig-ancestree', variable: 'KUBECONFIG_FILE')]) {
          sh """
            export KUBECONFIG=\${KUBECONFIG_FILE}
            kubectl create namespace ${K8S_NAMESPACE} --dry-run=client -o yaml | kubectl apply -f -
            # Ensure app DB secret exists (create once manually: see docs/CICD-CREDENTIALS.md)
            kubectl apply -f k8s/mysql-pvc.yaml
            kubectl apply -f k8s/mysql-deployment.yaml
            sleep 30
            kubectl apply -f k8s/app-deployment.yaml
            kubectl set image deployment/ancestree-web -n ${K8S_NAMESPACE} web=${DOCKER_HUB_IMAGE}:${env.BUILD_NUMBER} --record
            kubectl rollout status deployment/ancestree-web -n ${K8S_NAMESPACE} --timeout=120s
          """
        }
      }
    }
  }

  post {
    success {
      echo "Deployed. Access app via NodePort: http://<VM_IP>:30080"
    }
    failure {
      echo "Pipeline failed. Check logs."
    }
  }
}
