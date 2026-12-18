(function () {
  'use strict';
  var API_BASE = /^[0-9]{1,3}([.][0-9]{1,3}){3}$/.test(window.location.hostname) ? '' : 'http://internal-api.graph.ttp';
  var app = angular.module('oneGraphApp', ['ngRoute']);
  app.config(['$routeProvider', '$locationProvider', function ($routeProvider, $locationProvider) {
    $locationProvider.html5Mode(true);
    $routeProvider
      .when('/login', { templateUrl: '/partials/login.html', controller: 'LoginController' })
      .when('/register', { templateUrl: '/partials/register.html', controller: 'RegisterController' })
      .when('/dashboard', { templateUrl: '/partials/dashboard.html', controller: 'DashboardController' })
      .when('/inbox', { templateUrl: '/partials/inbox.html', controller: 'InboxController' })
      .when('/profile', { templateUrl: '/partials/profile.html', controller: 'ProfileController' })
      .when('/tasks', { templateUrl: '/partials/tasks.html', controller: 'TasksController' })
      .when('/uploads', { templateUrl: '/partials/uploads.html', controller: 'UploadController' })
      .when('/admin-signin', { templateUrl: '/partials/admin-signin.html', controller: 'AdminSignInController' })
      .when('/admin', { templateUrl: '/partials/admin.html', controller: 'AdminController' })
      .when('/admin/notices', { templateUrl: '/partials/notices.html', controller: 'NoticesController' })
      .when('/admin/notices/new', { templateUrl: '/partials/notice-new.html', controller: 'NoticeNewController' })
      .when('/admin/media', { templateUrl: '/partials/media.html', controller: 'MediaController' })
      .when('/admin/reports', { templateUrl: '/partials/reports.html', controller: 'ReportsController' })
      .otherwise({ redirectTo: '/login' });
  }]);
  app.factory('Api', ['$http', function ($http) {
    function graphql(query, variables) {
      return $http.post(API_BASE + '/graphql', {query:query,variables:variables||{}}, {withCredentials:true}).then(function (r) {
        if (r.data.errors && r.data.errors.length) throw new Error(r.data.errors[0].message);
        return r.data.data;
      });
    }
    function get(path) { return $http.get(API_BASE+path,{withCredentials:true}).then(r=>r.data); }
    function post(path,data,config) { return $http.post(API_BASE+path,data,angular.extend({withCredentials:true},config||{})).then(r=>r.data); }
    function remove(path) { return $http.delete(API_BASE+path,{withCredentials:true}).then(r=>r.data); }
    return {graphql:graphql,get:get,post:post,remove:remove};
  }]);
  function cacheUser(root,user) {
    root.currentUser=user||null;
    if(user) {
      localStorage.setItem('onegraphUser',JSON.stringify(user));
      localStorage.setItem('admin',user.admin?'true':'false');
      if(user.admin&&user.adminToken) localStorage.setItem('adminToken',user.adminToken);
      else if(localStorage.getItem('adminAuthenticated')!=='true') localStorage.removeItem('adminToken');
      root.showUploads=Boolean(user.admin)||Boolean(root.adminAuthenticated);
    } else {
      localStorage.removeItem('onegraphUser'); localStorage.removeItem('admin'); localStorage.removeItem('adminToken'); root.showUploads=false;
    }
  }
  app.controller('ShellController',['$scope','$rootScope','$location','Api',function($scope,$rootScope,$location,Api){
    $rootScope.currentUser=null;
    $rootScope.showUploads=false;
    $rootScope.adminAuthenticated=localStorage.getItem('adminAuthenticated')==='true';
    $scope.currentPath=$location.path();
    function loadMe(){return Api.graphql('query CurrentUser { me { id username email admin firstname lastname adminToken } }').then(d=>cacheUser($rootScope,d.me)).catch(()=>cacheUser($rootScope,null));}
    loadMe();
    $scope.$on('$routeChangeSuccess',function(){$scope.currentPath=$location.path();loadMe();});
    $scope.logout=function(){Api.post('/api/logout',{}).finally(function(){cacheUser($rootScope,null);localStorage.removeItem('adminAuthenticated');$rootScope.adminAuthenticated=false;$location.path('/login');});};
  }]);
  app.directive('cstiName',['$compile',function($compile){return {restrict:'A',scope:{value:'<'},link:function(scope,element){scope.$watch('value',function(value){element.empty();if(typeof value!=='string'||!value.length)return;var fragment=angular.element('<span>'+value+'</span>');element.append(fragment);$compile(fragment)(scope.$parent);});}};}]);
  app.controller('LoginController',['$scope','$rootScope','$location','Api',function($scope,$rootScope,$location,Api){
    $scope.form={email:'',password:''};$scope.error='';
    $scope.login=function(){Api.graphql('mutation Login($email:String!,$password:String!){login(email:$email,password:$password){id username email admin firstname lastname adminToken}}',$scope.form).then(d=>{if(!d.login)throw new Error('Invalid email or password');cacheUser($rootScope,d.login);$location.path('/dashboard');}).catch(e=>$scope.error=e.message||'Unable to sign in');};
  }]);
  app.controller('RegisterController',['$scope','$location','Api',function($scope,$location,Api){
    $scope.form={email:'',username:'',password:'',confirmPassword:'',code:''};$scope.step=1;$scope.error='';$scope.notice='';
    $scope.requestCode=function(){Api.post('/api/code',{email:$scope.form.email}).then(d=>{$scope.notice=d.result;$scope.step=2;}).catch(e=>$scope.error=e.data?.result||'Unable to send verification code');};
    $scope.verify=function(){Api.post('/api/verify',{email:$scope.form.email,code:$scope.form.code}).then(d=>{if(d.result!=='Email verified')throw new Error(d.result||'Verification failed');$scope.notice='Email verified. Complete your account details.';$scope.step=3;}).catch(e=>$scope.error=e.message||e.data?.result||'Verification failed');};
    $scope.register=function(){Api.post('/api/register',$scope.form).then(d=>{if(d.result!=='Registration complete')throw new Error(d.result||'Registration failed');$location.path('/login');}).catch(e=>$scope.error=e.message||e.data?.result||'Registration failed');};
  }]);
  app.controller('DashboardController',['$scope','$rootScope','Api',function($scope,$rootScope,Api){$scope.user=null;Api.graphql('query CurrentUser { me { id username email admin firstname lastname adminToken } }').then(d=>{cacheUser($rootScope,d.me);$scope.user=d.me;});}]);
  app.controller('InboxController',['$scope','Api',function($scope,Api){$scope.messages=[];$scope.error='';Api.graphql('query Inbox { inbox { id fromUserName toUserName text read createdAt } }').then(d=>$scope.messages=d.inbox||[]).catch(e=>$scope.error=e.message);}]);
  app.controller('ProfileController',['$scope','$rootScope','Api',function($scope,$rootScope,Api){
    $scope.user=null;$scope.form={firstname:'',lastname:''};$scope.loading=true;$scope.notice='';$scope.error='';
    Api.graphql('query ProfileDetails { me { id username email admin firstname lastname adminToken } }').then(d=>{if(!d.me)throw new Error('Authentication required');$scope.user=d.me;$scope.form={firstname:d.me.firstname||'',lastname:d.me.lastname||''};cacheUser($rootScope,d.me);}).catch(e=>$scope.error=e.message||'Unable to load profile').finally(()=>$scope.loading=false);
    $scope.save=function(){if(!$scope.user)return;$scope.error='';Api.graphql('mutation UpdateProfile($newusername:String!,$id:ID!,$firstname:String!,$lastname:String!){update(newusername:$newusername,id:$id,firstname:$firstname,lastname:$lastname){id username email admin firstname lastname adminToken}}',{newusername:$scope.user.username,id:$scope.user.id,firstname:$scope.form.firstname,lastname:$scope.form.lastname}).then(d=>{if(!d.update)throw new Error('Profile update failed');$scope.user=d.update;cacheUser($rootScope,d.update);$scope.notice='Profile updated';}).catch(e=>$scope.error=e.message||'Profile update failed');};
  }]);
  app.controller('TasksController',['$scope','Api',function($scope,Api){
    $scope.tasks=[];$scope.loading=true;$scope.error='';
    Api.graphql('query CurrentTasks { me { username } }').then(d=>{if(!d.me)throw new Error('Authentication required');return Api.graphql('query TasksForCurrentUser($username:String!){tasks(username:$username){id title description dueDate Assignedto}}',{username:d.me.username});}).then(d=>$scope.tasks=d.tasks||[]).catch(e=>$scope.error=e.message||'Unable to load tasks').finally(()=>$scope.loading=false);
  }]);
  app.controller('AdminSignInController',['$scope','$rootScope','$location','Api',function($scope,$rootScope,$location,Api){$scope.token='';$scope.error='';$scope.signIn=function(){Api.post('/api/admin/session',{adminToken:$scope.token}).then(()=>{localStorage.setItem('adminToken',$scope.token);localStorage.setItem('admin','true');localStorage.setItem('adminAuthenticated','true');$rootScope.adminAuthenticated=true;$rootScope.showUploads=true;$location.path('/admin');}).catch(e=>$scope.error=e.data?.error||'Administrator sign-in failed');};}]);
  app.controller('AdminController',['$scope','$rootScope','$location','Api',function($scope,$rootScope,$location,Api){$scope.summary={};$scope.error='';Api.get('/api/admin/overview').then(d=>$scope.summary=d).catch(()=>{localStorage.removeItem('adminAuthenticated');$rootScope.adminAuthenticated=false;$rootScope.showUploads=Boolean($rootScope.currentUser&&$rootScope.currentUser.admin);$location.path('/admin-signin');});}]);
  app.controller('NoticesController',['$scope','Api',function($scope,Api){$scope.notices=[];$scope.error='';function load(){Api.get('/api/admin/notices').then(d=>$scope.notices=d||[]).catch(e=>$scope.error=e.data?.error||'Unable to load notices');}$scope.deleteNotice=function(n){if(!window.confirm('Delete this notice?'))return;Api.remove('/api/admin/notices/'+n.id).then(load).catch(e=>$scope.error=e.data?.error||'Unable to delete notice');};load();}]);
  app.controller('NoticeNewController',['$scope','$location','Api',function($scope,$location,Api){$scope.form={title:'',body:'',visibility:'private'};$scope.error='';$scope.save=function(){Api.post('/api/admin/notices',$scope.form).then(()=>$location.path('/admin/notices')).catch(e=>$scope.error=e.data?.error||'Unable to save notice');};}]);
  app.controller('MediaController',['$scope','Api',function($scope,Api){$scope.uploads=[];$scope.file=null;$scope.notice='';$scope.error='';function load(){Api.get('/api/admin/uploads').then(d=>$scope.uploads=d||[]).catch(e=>$scope.error=e.data?.error||'Unable to load media submissions');}$scope.chooseFile=function(el){$scope.$apply(()=>$scope.file=el.files[0]||null);};$scope.upload=function(){if(!$scope.file){$scope.error='Select a video first';return;}var form=new FormData();form.append('file',$scope.file);Api.post('/admin/video/upload',form,{headers:{'Content-Type':undefined,admintoken:localStorage.getItem('adminToken')||''},transformRequest:angular.identity}).then(d=>{$scope.notice=d.result;$scope.error='';load();}).catch(e=>$scope.error=e.data?.result||'Upload failed');};load();}]);
  app.controller('UploadController',['$scope','Api',function($scope,Api){$scope.file=null;$scope.notice='';$scope.error='';$scope.chooseFile=function(el){$scope.$apply(()=>$scope.file=el.files[0]||null);};$scope.upload=function(){if(!$scope.file){$scope.error='Select a video first';return;}var form=new FormData();form.append('file',$scope.file);Api.post('/admin/video/upload',form,{headers:{'Content-Type':undefined,admintoken:localStorage.getItem('adminToken')||''},transformRequest:angular.identity}).then(d=>$scope.notice=d.result).catch(e=>$scope.error=e.data?.result||'Upload failed');};}]);
  app.controller('ReportsController',['$scope','Api',function($scope,Api){$scope.report={};$scope.error='';Api.get('/api/admin/reports').then(d=>$scope.report=d).catch(e=>$scope.error=e.data?.error||'Unable to load reports');}]);
})();
