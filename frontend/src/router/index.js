import { createRouter, createWebHistory } from 'vue-router';

// 直接使用异步导入定义异步组件
const NetworkCalc = () => import('../views/NetworkCalc.vue');
const IpSummary = () => import('../views/IpSummary.vue');
const IpConversion = () => import('../views/IpConversion.vue');
const IpFormat = () => import('../views/IpFormat.vue');
const SubnetCalc = () => import('../views/SubnetCalc.vue');
const IpLocation = () => import('../views/IpLocation.vue');
const DnsQuery = () => import('../views/DnsQuery.vue');
const LoanCalc = () => import('../views/LoanCalc.vue');
const NetworkTest = () => import('../views/NetworkTest.vue');
const EncodingTools = () => import('../views/EncodingTools.vue');

const routes = [
  { path: '/', redirect: '/network-calc' },
  { path: '/network-calc', name: 'NetworkCalc', component: NetworkCalc },
  { path: '/ip-summary', name: 'IpSummary', component: IpSummary },
  { path: '/ip-conversion', name: 'IpConversion', component: IpConversion },
  { path: '/ip-format', name: 'IpFormat', component: IpFormat },
  { path: '/subnet-calc', name: 'SubnetCalc', component: SubnetCalc },
  { path: '/ip-location', name: 'IpLocation', component: IpLocation },
  { path: '/dns-query', name: 'DnsQuery', component: DnsQuery },
  { path: '/loan-calc', name: 'LoanCalc', component: LoanCalc },
  { path: '/network-test', name: 'NetworkTest', component: NetworkTest },
  { path: '/encoding-tools', name: 'EncodingTools', component: EncodingTools }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
