// A local text editor for the flag machine. Nothing here interprets host code.
// F9 is still the external file. Drafts and saved copies are separate.
#include "QinMode.h"
#include "InputKeyEventArgs.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Framework/Application/SlateApplication.h"
#include "Fonts/CompositeFont.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/PlatformProcess.h"
#include "Brushes/SlateColorBrush.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SMultiLineEditableTextBox.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SBoxPanel.h"
#include "UnrealClient.h"

namespace StudyColors {
    static const FLinearColor Paper(.956f,.875f,.706f,1.f);
    static const FLinearColor Cream(.82f,.755f,.665f,1.f);
    static const FLinearColor Umber(.105f,.064f,.037f,1.f);
    static const FLinearColor Mark(.985f,.582f,.183f,1.f);
    static const FLinearColor Cinnabar(.41f,.062f,.018f,1.f);
    static const FLinearColor Seal(.367f,.809f,.675f,1.f);
    static const FLinearColor Alert(1.f,.327f,.135f,1.f);
}
using namespace StudyColors;

class SQinStudy final : public SCompoundWidget {
    friend class AQinMode;
    SLATE_BEGIN_ARGS(SQinStudy) {}
        SLATE_ARGUMENT(AQinMode*, Host)
    SLATE_END_ARGS()
    TWeakObjectPtr<AQinMode> Host;
    TSharedPtr<SMultiLineEditableTextBox> Text;
    TSharedPtr<FStandaloneCompositeFont> CN;
    FButtonStyle Frame,ApplyButton;
    FEditableTextBoxStyle Sheet;
    FSlateColorBrush Veil{FLinearColor(.003f,.003f,.005f,.74f)};
    FSlateColorBrush Board{FLinearColor(.019f,.018f,.019f,.995f)};
    FSlateColorBrush Metal{FLinearColor(.46f,.297f,.146f,.97f)};
    FSlateColorBrush Ink{FLinearColor(.008f,.009f,.012f,1.f)};
    FString Note,Error;
    bool Valid=false;
    int32 ErrorLine=0,Instructions=0;
    FString saved;
    enum Action { Leave,Load,Run,Check,Example,CopyCurrent,Revert,Save,OpenSaved,Folder };
    FSlateFontInfo Font(int n)const {return FSlateFontInfo(CN,n,FName("Regular"));}
    FString contents()const {
        return Text->GetText().ToString().Replace(TEXT("\r\n"),TEXT("\n")).Replace(TEXT("\r"),TEXT("\n"));
    }
    TSharedRef<SWidget> Label(FString line,int size,FLinearColor color,bool number=false) {
        return SNew(STextBlock).Text(FText::FromString(line)).Font(number?FCoreStyle::GetDefaultFontStyle("Bold",size):Font(size)).ColorAndOpacity(color);
    }
    TSharedRef<SWidget> Btn(Action cmd,const TCHAR* msg,float width,int font=14) {
        return SNew(SBox).WidthOverride(width).HeightOverride(45)
            [SNew(SButton).ButtonStyle(cmd==Run?&ApplyButton:&Frame)
              .HAlign(HAlign_Center).VAlign(VAlign_Center).ContentPadding(FMargin(2,0)).IsFocusable(false)
              .OnClicked_Lambda([this,cmd](){action(cmd);return FReply::Handled();})
              [Label(msg,font,Paper)]];
    }
    TSharedRef<SWidget> Rule() {
        return SNew(SBox).HeightOverride(1)[SNew(SBorder).BorderImage(&Metal).Padding(0)];
    }
    TSharedRef<SWidget> Reference() {
        auto info=SNew(SVerticalBox);
        auto gap=[info](float h){info->AddSlot().AutoHeight()[SNew(SBox).HeightOverride(h)];};
        auto item=[this,info](const TCHAR* left,const TCHAR* right){
            info->AddSlot().AutoHeight().Padding(0,6)[SNew(SHorizontalBox)
                +SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[Label(left,13,Paper,true)]
                +SHorizontalBox::Slot().AutoWidth()[Label(right,14,Cream)]];
        };
        info->AddSlot().AutoHeight()[Label(TEXT("指 令 速 查"),20,Paper)];
        gap(15);info->AddSlot().AutoHeight()[Rule()];gap(7);
        item(TEXT("LDI 13     ADDI 29"),TEXT("载入常数，再加 29"));
        item(TEXT("STA N     LDA N"),TEXT("写入、读出地址 N"));
        item(TEXT("ADD N    SUB N"),TEXT("按地址加减"));
        item(TEXT("ANDI 1    XORI 1"),TEXT("保留、翻转最低位"));
        item(TEXT("SHL        SHR"),TEXT("逻辑移一位"));
        item(TEXT("JZ L       JNZ L"),TEXT("结果为零、非零时跳转"));
        item(TEXT("JC L       JNC L"),TEXT("进位、无进位时跳转"));
        item(TEXT("OUT       HLT"),TEXT("传令、停机"));
        gap(12);info->AddSlot().AutoHeight()[Rule()];gap(14);
        info->AddSlot().AutoHeight()[Label(TEXT("每条指令占两字节。数值范围 0 至 255。"),14,Paper)];
        gap(8);info->AddSlot().AutoHeight()[Label(TEXT("用 L: 定义标签，用分号或 # 写注释。"),14,Cream)];
        gap(8);info->AddSlot().AutoHeight()[Label(TEXT("在末尾写 ORG 240 和 N: BYTE 0，分两行。"),14,Cream)];
        gap(21);
        info->AddSlot().AutoHeight()[SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth()[Btn(Example,TEXT("加法例题"),119)]
            +SHorizontalBox::Slot().AutoWidth().Padding(9,0)[Btn(CopyCurrent,TEXT("取当前程序"),142)]
            +SHorizontalBox::Slot().AutoWidth()[Btn(Revert,TEXT("撤回替换"),119)]];
        gap(11);
        info->AddSlot().AutoHeight()[SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth()[Btn(OpenSaved,TEXT("上次存稿"),119)]
            +SHorizontalBox::Slot().AutoWidth().Padding(9,0)[Btn(Folder,TEXT("打开目录"),142)]
            +SHorizontalBox::Slot().AutoWidth()[Btn(Check,TEXT("查错"),119)]];
        return info;
    }
    void validate(const FString& str){
        const auto parsed=qin::assemble(TCHAR_TO_UTF8(*str));
        Valid=bool(parsed);ErrorLine=parsed.errorLine;Instructions=parsed.instructions;
        Error=Valid?FString():UTF8_TO_TCHAR(parsed.error.c_str());
        const struct {const TCHAR* from;const TCHAR* to;} answers[]={
            {TEXT("source >64 KiB"),TEXT("内容超过 64 KiB")},
            {TEXT("no instruction"),TEXT("请写入至少一条指令")},
            {TEXT("program exceeds RAM"),TEXT("程序超过 256 字节")},
            {TEXT("overlap"),TEXT("该地址已被占用")},
            {TEXT("invalid label"),TEXT("标签请使用字母、数字和下划线，首位不能是数字")},
            {TEXT("label outside RAM"),TEXT("标签超出存储范围")},
            {TEXT("duplicate label"),TEXT("标签重名")},
            {TEXT("argument count"),TEXT("请检查操作数的数量")},
            {TEXT("unknown opcode"),TEXT("无法识别的指令")},
            {TEXT("unknown label or invalid byte"),TEXT("未定义的标签或数值超出范围")}
        };
        for(const auto& x:answers)if(Error==x.from){Error=x.to;break;}
    }
    void replace(const FString& next){
        if(next==contents()){Note=TEXT("内容相同");return;}
        Host->PreviousText=contents();Host->HasPrevious=true;
        Text->SetText(FText::FromString(next));Text->GoTo(FTextLocation(0,0));Text->ScrollTo(FTextLocation(0,0));
        validate(next);Note=TEXT("已换稿，可点右侧「撤回替换」");
    }
    void save(){
        const auto value=contents();
        FTCHARToUTF8 utf8(*value);
        if(utf8.Length()>65536){Note=TEXT("存稿超过 64 KiB");return;}
        const FString dir=Host->StudyPath();
        IFileManager::Get().MakeDirectory(*dir,true);
        const FString name=FDateTime::Now().ToString(TEXT("TS_%Y%m%d_%H%M%S_%s"))+TEXT(".qin");
        if(!FFileHelper::SaveStringToFile(value,*(dir/name),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
                                        &IFileManager::Get(),FILEWRITE_NoReplaceExisting)){
            Note=TEXT("无法保存新副本，请检查目录权限或稍后重试");return;
        }
        Note=TEXT("已存    ")+name;saved=dir/name;
    }
    void latest(){
        const FString dir=Host->StudyPath();
        TArray<FString> names;
        auto& files=IFileManager::Get();
        files.FindFiles(names,*(dir/TEXT("TS_*.qin")),true,false);names.Sort();
        if(names.IsEmpty()){Note=TEXT("存稿目录里还没有副本");return;}
        const auto file=dir/names.Last();
        FString str;
        if(files.FileSize(*file)>65536||!FFileHelper::LoadFileToString(str,*file)){
            Note=TEXT("未能读取该副本");return;
        }
        replace(str);
    }
    void action(Action what){
        if(!Host.IsValid()||Host->StudyAction>=0)return;
        Note.Empty();
        if(what==Leave){Host->StudyAction=0;return;}
        const auto data=contents();
        if(what==Save)save();
        if(what==OpenSaved)latest();
        if(what==Folder){
            const auto dir=Host->StudyPath();
            IFileManager::Get().MakeDirectory(*dir,true);
            FPlatformProcess::ExploreFolder(*IFileManager::Get().ConvertToAbsolutePathForExternalAppForWrite(*dir));
            return;
        }
        if(what==CopyCurrent)replace(Host->CurrentPage);
        if(what==Example)replace(TEXT("; 修改两个数，看看传回的结果\nLDI 13\nADDI 29\nOUT\nHLT\n"));
        if(what==Revert){
            if(Host->HasPrevious){const auto tmp=Host->PreviousText;replace(tmp);}
            else Note=TEXT("尚未替换过草稿");
        }
        if(what==Check||what==Run||what==Load){
            validate(data);
            if(Valid&&what!=Check){
                Host->StudyAction=what==Run?2:1;return;
            }
            if(!Valid){
                FTextLocation where(FMath::Max(0,ErrorLine-1),0);
                Text->GoTo(where);Text->ScrollTo(where);
                Note=TEXT("已定位到错误行");
            }else Note=TEXT("汇编通过，尚未更改阵列");
        }
        focus();
    }
    FText status()const {
        if(!Valid)return FText::FromString(FString::Printf(TEXT("第 %d 行    %s"),FMath::Max(1,ErrorLine),*Error));
        return FText::FromString(FString::Printf(TEXT("汇编通过    %d 条指令"),Instructions));
    }
public:
    void focus(){if(FSlateApplication::IsInitialized())FSlateApplication::Get().SetKeyboardFocus(Text,EFocusCause::SetDirectly);}
    virtual FReply OnPreviewKeyDown(const FGeometry&,const FKeyEvent& e)override {
        FKey key=e.GetKey();
        if(key==EKeys::Escape){action(Leave);return FReply::Handled();}
        if(key==EKeys::F5||(key==EKeys::Enter&&e.IsControlDown())){action(Run);return FReply::Handled();}
        if(key==EKeys::S&&e.IsControlDown()){action(Save);return FReply::Handled();}
        if(key==EKeys::Tab&&!e.IsControlDown()){Text->InsertTextAtCursor(FString(TEXT("    ")));return FReply::Handled();}
        return FReply::Unhandled();
    }

    void Construct(const FArguments& args){
        Host=args._Host;
        CN=MakeShared<FStandaloneCompositeFont>(FName("Regular"),
            FPaths::ProjectContentDir()/TEXT("Qin/Fonts/LXGWWenKai-Regular.ttf"),EFontHinting::Auto,EFontLoadingPolicy::LazyLoad);
        Frame=FCoreStyle::Get().GetWidgetStyle<FButtonStyle>("Button");
        Frame.SetNormal(FSlateColorBrush(FLinearColor(.051f,.044f,.039f,1.f)))
             .SetHovered(FSlateColorBrush(FLinearColor(.21f,.111f,.046f,1.f)))
             .SetPressed(FSlateColorBrush(Umber)).SetNormalPadding(FMargin(0)).SetPressedPadding(FMargin(0));
        ApplyButton=Frame;
        ApplyButton.SetNormal(FSlateColorBrush(Cinnabar)).SetHovered(FSlateColorBrush(FLinearColor(.67f,.173f,.066f,1.f)));
        Sheet=FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>("NormalEditableTextBox");
        Sheet.SetBackgroundImageNormal(Ink).SetBackgroundImageHovered(Ink).SetBackgroundImageFocused(Ink)
            .SetBackgroundImageReadOnly(Ink).SetForegroundColor(Paper);
        auto Lettering=Sheet.TextStyle;
        Lettering.SetFont(Font(16)).SetColorAndOpacity(Paper);
        Lettering.SetSelectedBackgroundColor(FLinearColor(.29f,.128f,.046f,.91f));
        Sheet.SetTextStyle(Lettering);
        const FString start=Host->HasDraft?Host->DraftText:Host->CurrentPage;
        validate(start);
        auto header=SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Label(TEXT("书  案"),25,Paper)]
            +SHorizontalBox::Slot().FillWidth(1).Padding(28,4,0,0).VAlign(VAlign_Center)
                [Label(TEXT("天 枢    /    八位汇编      ·      256 字节存储      ·      256 字节查表"),15,Mark)]
            +SHorizontalBox::Slot().AutoWidth()[Btn(Leave,TEXT("Esc    收起草稿"),178,15)];
        auto paper=SNew(SVerticalBox)
            +SVerticalBox::Slot().AutoHeight().Padding(0,0,0,13)
            [SNew(SHorizontalBox)
               +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Label(TEXT("竹 简"),20,Paper)]
               +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(20,3,0,0)
               [Label(Host->HasDraft?TEXT("已恢复本次草稿"):TEXT("已抄入当前程序"),14,Cream)]
               +SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center).HAlign(HAlign_Right)
               [SNew(STextBlock).Font(Font(14)).ColorAndOpacity(Cream).Text_Lambda([this](){
                    if(!Text.IsValid())return FText();
                    auto p=Text->GetCursorLocation();
                    return FText::FromString(FString::Printf(TEXT("行   %d       列   %d"),p.GetLineIndex()+1,p.GetOffset()+1));
                })]]
            +SVerticalBox::Slot().FillHeight(1.f)
            [SNew(SBorder).BorderImage(&Metal).Padding(1)
                [SAssignNew(Text,SMultiLineEditableTextBox)
                    .Style(&Sheet).Text(FText::FromString(start))
                    .Font(Font(16)).ForegroundColor(Paper).FocusedForegroundColor(Paper)
                    .Padding(FMargin(22,13,10,13)).Margin(FMargin(0)).LineHeightPercentage(1.11f)
                    .AllowMultiLine(true).AutoWrapText(true).ClearKeyboardFocusOnCommit(false)
                    .MaximumLength(65536).SelectAllTextWhenFocused(false)
                    .OnTextChanged_Lambda([this](const FText& v){Note.Empty();validate(v.ToString());})]]
            +SVerticalBox::Slot().AutoHeight().Padding(0,10,0,0)
            [SNew(SHorizontalBox)
             +SHorizontalBox::Slot().AutoWidth()[SNew(STextBlock).Font(Font(15))
               .ColorAndOpacity_Lambda([this](){return FSlateColor(Valid?Seal:Alert);})
               .Text(this,&SQinStudy::status)]
             +SHorizontalBox::Slot().FillWidth(1).HAlign(HAlign_Right).VAlign(VAlign_Center)
               [SNew(STextBlock).Font(Font(13)).ColorAndOpacity(Mark)
                  .Text_Lambda([this](){return FText::FromString(Note);})]];
        auto footer=SNew(SHorizontalBox)
            +SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
               [Label(TEXT("收起保留本次草稿。存副本另建文件，保留 user.qin。"),14,Cream)]
            +SHorizontalBox::Slot().AutoWidth()[Btn(Save,TEXT("Ctrl + S    存副本"),195)]
            +SHorizontalBox::Slot().AutoWidth().Padding(14,0)[Btn(Load,TEXT("装入，等候单步"),213)]
            +SHorizontalBox::Slot().AutoWidth()[Btn(Run,TEXT("Ctrl + Enter    发令"),223,15)];
        ChildSlot
        [SNew(SBorder).BorderImage(&Veil).Padding(0)
          [SNew(SScaleBox).Stretch(EStretch::ScaleToFit).HAlign(HAlign_Center).VAlign(VAlign_Center)
            [SNew(SBox).WidthOverride(1600).HeightOverride(900).Padding(FMargin(91,49))
              [SNew(SBorder).BorderImage(&Metal).Padding(1)
                [SNew(SBorder).BorderImage(&Board).Padding(FMargin(37,26))
                  [SNew(SVerticalBox)
                    +SVerticalBox::Slot().AutoHeight()[header]
                    +SVerticalBox::Slot().AutoHeight().Padding(0,19,0,22)[Rule()]
                    +SVerticalBox::Slot().FillHeight(1.f)
                     [SNew(SHorizontalBox)
                        +SHorizontalBox::Slot().FillWidth(1.f).Padding(0,0,43,0)[paper]
                        +SHorizontalBox::Slot().AutoWidth()
                         [SNew(SBox).WidthOverride(398)[Reference()]]]
                    +SVerticalBox::Slot().AutoHeight().Padding(0,24,0,21)[Rule()]
                    +SVerticalBox::Slot().AutoHeight()[footer]
                  ]
                ]
              ]
            ]
          ]
        ];
    }
};

FString AQinMode::StudyPath()const
{
    return FPaths::ConvertRelativePathToFull(Storage/TEXT("Scrolls"));
}
void AQinMode::StudyOpen()
{
    if(Study.IsValid()||!GetWorld()||!FSlateApplication::IsInitialized()||!Driver||bMovie)return;
    auto* vp=GetWorld()->GetGameViewport();
    if(!vp)return;
    Editing=-1;bQuiet=bMenu=bExit=false;TipLife=0.;
    StudyAction=-1;
    SAssignNew(Study,SQinStudy).Host(this);
    vp->AddViewportWidgetContent(Study.ToSharedRef(),120);
    if(!bTrial){
        Driver->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(Study->Text)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        Driver->bShowMouseCursor=true;
    }
    Study->focus();
}
void AQinMode::StudyShutdown()
{
    if(!Study.IsValid())return;
    if(GetWorld())if(auto* vp=GetWorld()->GetGameViewport())vp->RemoveViewportWidgetContent(Study.ToSharedRef());
    Study.Reset();
}
void AQinMode::EndPlay(const EEndPlayReason::Type Reason)
{
    StudyShutdown();
    Super::EndPlay(Reason);
}
void AQinMode::StudyTick()
{
    if(StudyAction<0)return;
    DraftText=Study->contents();HasDraft=true;
    StudyShutdown();
    if(Driver)Driver->FlushPressedKeys();
    SetMouse(true);
    FSlateApplication::Get().SetAllUserFocusToGameViewport();
    if(StudyAction>0){
        ActiveText=DraftText;
        if(LoadProgram(7,StudyAction==2)){
            Say(FString::Printf(TEXT("已装入新简    %d 条指令    ·    %s"),Listing.instructions,
                StudyAction==2?TEXT("开始运行"):TEXT("N 单步，空格运行")));
        }
    }
    StudyAction=-1;
}


void AQinMode::StudyTest(int32 f)
{
    // Exercise the same keyboard routing and the same .qin compiler as a user.
    // Test records have their own path supplied via -QinStorage.
    const FString src=TEXT("LDI 7\nSHL\nADDI 5\nSTA 240\nOUT\nHLT");
    auto Shot=[this](FString name){
        FString path=FPaths::ConvertRelativePathToFull(Storage/TEXT("Preview")/Run+TEXT("_")+name+TEXT(".png"));
        IFileManager::Get().MakeDirectory(*FPaths::GetPath(path),true);
        FScreenshotRequest::RequestScreenshot(path,true,false);
    };
    auto Key=[](FKey key,bool ctrl=false){
        FModifierKeysState mods(false,false,ctrl,false,false,false,false,false,false);
        FKeyEvent e(key,mods,FInputDeviceId::CreateFromInternalId(0),false,0,0);
        auto& app=FSlateApplication::Get();
        app.ProcessKeyDownEvent(e);app.ProcessKeyUpEvent(e);
    };
    if(f==0){
        if(Report.IsEmpty())Report=TEXT("result\tframe\ttest\n");
        OpenView(4);Speed=5;LoadProgram(0,false);
    }
    if(f==4||f==6||f==89||f==91||f==229||f==231){
        Driver->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),EKeys::E,
            f==4||f==89||f==229?IE_Pressed:IE_Released,FPlatformTime::Cycles64()));
    }
    if(f==13){
        Check(Study.IsValid()&&Study->Valid&&Study->Instructions==15&&Study->contents().Contains(TEXT("loop:")),TEXT("E begins by transcribing the 15-instruction sum"));
        if(Study.IsValid())Check(Study->Text->HasKeyboardFocus()||Study->Text->HasFocusedDescendants(),TEXT("the local text widget owns keyboard focus"));
    }
    if(f==20)Shot(TEXT("study"));
    if(f==25&&Study.IsValid()){
        Study->Text->SelectAllText();Study->Text->InsertTextAtCursor(FString(TEXT("LDI 7\nADDI 380\nOUT\nHLT")));
    }
    if(f==29&&Study.IsValid())Key(EKeys::Enter,true);
    if(f==34){
        Check(Study.IsValid()&&!Study->Valid&&Study->ErrorLine==2&&Study->Text->GetCursorLocation().GetLineIndex()==1&&Unit->retired==0&&Program==0,
              TEXT("Ctrl Enter on byte 380 points to line two and does not replace the CPU"));
        Shot(TEXT("error"));
    }
    if(f==40&&Study.IsValid()){
        Study->Text->SelectAllText();Study->Text->InsertTextAtCursor(src);
    }
    if(f==43&&Study.IsValid())Study->action(SQinStudy::Example);
    if(f==47&&Study.IsValid()){
        Check(Study->Valid&&Study->Instructions==4,TEXT("example is a valid four-instruction program"));
        Study->action(SQinStudy::Revert);
    }
    if(f==53&&Study.IsValid())Key(EKeys::S,true);
    if(f==59&&Study.IsValid()){
        FString back;
        Check(FFileHelper::LoadFileToString(back,*Study->saved)&&back==src,TEXT("Ctrl S writes only a new .qin and round trips the exact six instructions"));
        Shot(TEXT("save"));
    }
    if(f==63&&Study.IsValid())Study->action(SQinStudy::CopyCurrent);
    if(f==65&&Study.IsValid())Study->action(SQinStudy::OpenSaved);
    if(f==69&&Study.IsValid()){
        Check(Study->Valid&&Study->contents()==src,TEXT("re-open latest from the managed scroll directory"));
        Key(EKeys::Escape);
    }
    if(f==81)Check(!Study.IsValid()&&Program==0&&HasDraft&&DraftText==src&&Unit->retired==0,
                  TEXT("Esc preserves the live program and an independent draft"));
    if(f==98){
        Check(Study.IsValid()&&Study->contents()==src,TEXT("E restores the draft verbatim"));
        if(Study.IsValid())Key(EKeys::Enter,true);
    }
    if(f==117){
        Check(!Study.IsValid()&&Program==7&&Unit->issued==1&&Unit->out==19&&Unit->field.read(240)==19&&Unit->retired==6,
            TEXT("keyboard launch uses real ALU and RAM: (7 << 1) + 5 = 19"));
        Take(Run+TEXT("_written"));
    }
    if(f==222)Check(Relay.last==19&&Relay.arrived==1&&ReadDials()==19&&!Relay.faults,TEXT("written code arrives at the physical dials"));
    if(f==240&&Study.IsValid())Study->action(SQinStudy::Load);
    if(f==245){
        Check(!Study.IsValid()&&Program==7&&!bAuto&&Unit->retired==0&&Unit->field.read(240)==0,TEXT("load without running initializes the data and waits"));
        Apply(EQinCmd::Step);
    }
    if(f==247)Check(Unit->retired==1&&Unit->acc==7&&ActiveText==src,TEXT("one step from the notebook retires just LDI 7"));
    if(f>=253)BannerTest(f-253);
}

