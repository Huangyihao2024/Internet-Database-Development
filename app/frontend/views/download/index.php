<?php
/**
 * 绿茵数据团队：frontend/views/download/index.php
 * 用途：按团队与成员展示课程材料下载入口。
 * 负责人：黄奕浩 2413581；由AI辅助编写，保留原Yii框架署名。
 */
use yii\helpers\Html;
$this->title='作业下载 · 绿茵视界';
$team=[];$personal=[];
foreach($files as $file){
 if($file->scope==='team'){$team[]=$file;continue;}
 $label='个人作业';
 if(preg_match('/\((\d{7})_([^\)]+)\)/u',$file->title,$match))$label=$match[2].' · '.$match[1];
 $personal[$label][]=$file;
}
?>
<div class="eyebrow">COURSEWORK ARCHIVE</div>
<h1>课程作业下载</h1>
<p class="muted">团队报告、展示PPT与录屏集中提供下载，个人作业按成员分组，提供PDF和完整ZIP。</p>
<?php $sections=['团队材料'=>$team]+$personal;foreach($sections as $label=>$items): ?>
<section class="card" style="margin:24px 0;padding:24px">
<h2 style="margin-top:0"><?= Html::encode($label) ?></h2>
<div style="overflow-x:auto"><table><thead><tr><th>文件</th><th>操作</th></tr></thead><tbody>
<?php foreach($items as $file): ?><tr><td><?= Html::encode($file->title) ?></td><td>
<?php if($file->resolvedPath()): ?><?= Html::a('下载',['file','id'=>$file->id],['class'=>'button']) ?>
<?php else: ?><span class="muted">文件暂不可用</span><?php endif ?>
</td></tr><?php endforeach ?>
</tbody></table></div></section>
<?php endforeach ?>
