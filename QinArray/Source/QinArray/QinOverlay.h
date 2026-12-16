#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "ConsoleKeys.h"
#include "QinOverlay.generated.h"

class AQinMode;
struct FStandaloneCompositeFont;

struct FQinHotspot {
    FVector2D A,B;
    EQinCmd Cmd;
    int32 Value;
    bool Contains(float X,float Y)const{return X>=A.X&&X<=B.X&&Y>=A.Y&&Y<=B.Y;}
};
UCLASS()
class QINARRAY_API AQinOverlay : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
    bool Hit(float X,float Y,EQinCmd& Cmd,int32& Value)const;
private:
    using K=EQinCmd;
    using Ink=FLinearColor;
    AQinMode* D=nullptr;
    TSharedPtr<FStandaloneCompositeFont> Brush;
    TArray<FQinHotspot> Buttons;
    float S=1,W=1600,H=900,MouseX=-1,MouseY=-1;
    void Fill(float X,float Y,float A,float B,Ink Color);
    void Stroke(float X,float Y,float A,float B,Ink Color,float T=1.f);
    void Edge(float X,float Y,float A,float B,Ink Color,float T=1.f);
    void Shade(float X,float Y,float A,float B,float Dark,bool Reverse=false);
    void Print(float X,float Y,const FString& String,float Size,Ink Color,int Align=0,int Face=0);
    bool Area(float X,float Y,float A,float B,K Cmd,int Value=0);
    void Button(float X,float Y,float A,float B,const FString& String,K Cmd,int Value=0,bool Active=false,float Size=16,int Face=0);
    void Seal(float X,float Y,float A);
    void Signal(float X,float Y,float Size,int Value);
    void Top();
    void ConsoleBar();
    void HomePage();
    void GatePage();
    void BitPage();
    void HandsPage();
    void CodePage();
    void BannerPage();
    void RelayPage();
    void SkyPage();
    void HeavenPage();
    void Tour();
    void SurveyTile();
    void Prompt();
    void Capture();
    void EdictText();
    void EpochText();
};
