const base = {
    get() {
        return {
            url : "http://localhost:8080/cloudranking/",
            name: "cloudranking",
            // 退出到首页链接
            indexUrl: 'http://localhost:8080/front/dist/index.html'
        };
    },
    getProjectName(){
        return {
            projectName: "基于Python网易云排行榜数据分析系统设计与实现"
        } 
    }
}
export default base
