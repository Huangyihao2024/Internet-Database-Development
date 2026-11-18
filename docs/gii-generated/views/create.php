<?php
/**
 * 用途：Yii2 Gii生成示例，供模型与CRUD实现对照。
 * 文件：docs/gii-generated/views/create.php
 * 维护成员：王乐之（2411302）；保留原生成内容与署名。
 */


use yii\helpers\Html;

/** @var yii\web\View $this */
/** @var common\models\FootballMatch $model */

$this->title = 'Create Football Match';
$this->params['breadcrumbs'][] = ['label' => 'Football Matches', 'url' => ['index']];
$this->params['breadcrumbs'][] = $this->title;
?>
<div class="football-match-create">

    <h1><?= Html::encode($this->title) ?></h1>

    <?= $this->render('_form', [
        'model' => $model,
    ]) ?>

</div>
